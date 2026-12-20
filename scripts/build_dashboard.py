#!/usr/bin/env python3
"""Build the read-only standards dashboard as one HTML file.

Shows pull requests to dev that change standards/ or skills/, what each standard's
new wording is, and whether every Google Doc could be read. Feedback happens on
GitHub; this page only links to it.

Text from Google Docs and pull requests is untrusted, so everything is escaped.

Usage: python3 scripts/build_dashboard.py STATUS_FILE OUT_DIR [--prs FILE]
  --prs  read pull requests from a JSON file instead of GitHub, for a local preview
"""
import argparse
import base64
import difflib
import hashlib
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANILA = timezone(timedelta(hours=8))
PR_FIELDS = (
    "number,title,url,state,isDraft,isCrossRepository,createdAt,closedAt,"
    "files,reviewDecision,latestReviews,headRefOid"
)
MAX_CHANGES = 40
CONTEXT_WORDS = 14


# ---- Collect ----------------------------------------------------------------


def run(*command):
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout


def load_prs():
    """Open PRs, then recently closed ones. PRs from forks are left out."""
    prs = []
    for state, limit in (("open", "50"), ("closed", "30")):
        prs += json.loads(
            run("gh", "pr", "list", "--base", "dev", "--state", state, "--limit", limit, "--json", PR_FIELDS)
        )
    return prs


def is_relevant(pr):
    return not pr["isCrossRepository"] and any(
        f["path"].startswith(("standards/", "skills/")) for f in pr["files"]
    )


def read_versions(pr, name):
    """Return a standard's text before and after a pull request."""
    head = pr["headRefOid"]
    if not re.fullmatch(r"[0-9a-f]{40}", head):
        raise ValueError("unexpected commit id")
    run("git", "fetch", "--quiet", "origin", head)
    base = run("git", "merge-base", "origin/dev", head).strip()
    texts = []
    for commit in (base, head):
        try:
            texts.append(run("git", "show", f"{commit}:standards/{name}.md"))
        except subprocess.CalledProcessError:
            texts.append("")  # the file doesn't exist in that version
    return texts


def last_changed(name):
    date = run("git", "log", "-1", "--format=%cI", "origin/dev", "--", f"standards/{name}.md").strip()
    return date or None


# ---- Compare wording --------------------------------------------------------


def readable_lines(markdown):
    """Turn Markdown into (section, plain text) pairs that are easy to read."""
    section, lines = "", []
    for line in markdown.splitlines():
        if line.startswith("<!--") or re.fullmatch(r"[\s|:-]*", line):
            continue
        text = re.sub(r"\\(.)", r"\1", line)
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        text = text.replace("**", "").replace("|", " ")
        text = re.sub(r"(?<!\w)\*|\*(?!\w)", "", text)
        heading = re.match(r"\s*#+\s+(.*)", text)
        if heading:
            text = section = heading[1].strip()
        text = " ".join(text.split())
        if text:
            lines.append((section, text))
    return lines


def mark_words(old, new):
    """HTML with removed words in <del>, added words in <ins>, long gaps shortened."""
    a, b = old.split(), new.split()
    parts = []
    codes = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    for index, (kind, a1, a2, b1, b2) in enumerate(codes):
        if kind == "equal":
            words = a[a1:a2]
            first, last = index == 0, index == len(codes) - 1
            keep = CONTEXT_WORDS if first or last else CONTEXT_WORDS * 2
            if len(words) > keep + 4:
                if first:
                    words = ["…"] + words[-CONTEXT_WORDS:]
                elif last:
                    words = words[:CONTEXT_WORDS] + ["…"]
                else:
                    words = words[:CONTEXT_WORDS] + ["…"] + words[-CONTEXT_WORDS:]
            parts.append(escape(" ".join(words)))
            continue
        if a2 > a1:
            parts.append(f"<del>{escape(' '.join(a[a1:a2]))}</del>")
        if b2 > b1:
            parts.append(f"<ins>{escape(' '.join(b[b1:b2]))}</ins>")
    return " ".join(parts)


def wording_changes(old, new):
    """Return (section, html) for each changed line."""
    a, b = readable_lines(old), readable_lines(new)
    matcher = difflib.SequenceMatcher(None, [t for _, t in a], [t for _, t in b], autojunk=False)
    changes = []
    for kind, a1, a2, b1, b2 in matcher.get_opcodes():
        if kind == "equal":
            continue
        for i in range(max(a2 - a1, b2 - b1)):
            before = a[a1 + i] if a1 + i < a2 else None
            after = b[b1 + i] if b1 + i < b2 else None
            section = (after or before)[0]
            changes.append((section, mark_words(before[1] if before else "", after[1] if after else "")))
    return changes


# ---- Render -----------------------------------------------------------------


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def show_date(value):
    return f"{parse_time(value).astimezone(MANILA):%b %-d, %Y}"


def age(value, now):
    days = (now - parse_time(value)).days
    return "today" if days < 1 else "1 day" if days == 1 else f"{days} days"


def review_state(pr):
    """Return (css class, icon, label)."""
    decision = pr["reviewDecision"]
    if not decision:
        # Set only when the branch requires reviews. Otherwise count members' reviews.
        states = {
            review["state"]
            for review in pr["latestReviews"]
            if review["authorAssociation"] in ("OWNER", "MEMBER", "COLLABORATOR")
        }
        decision = next((s for s in ("CHANGES_REQUESTED", "APPROVED") if s in states), "")
    if pr["isDraft"]:
        return "muted", "○", "Draft"
    if decision == "CHANGES_REQUESTED":
        return "bad", "✕", "Changes requested"
    if decision == "APPROVED":
        return "good", "✓", "Approved, ready to merge"
    return "wait", "●", "Needs review"


def show_title(title):
    """Drop the commit prefix: 'docs(skills): clarify x' becomes 'Clarify x'."""
    plain = re.sub(r"^[a-z]+(\([^)]*\))?!?:\s*", "", title) or title
    return escape(plain[0].upper() + plain[1:])


def badge(kind, icon, label):
    return f'<span class="badge {kind}"><span aria-hidden="true">{icon}</span> {escape(label)}</span>'


def safe_url(url):
    return escape(url if url.startswith("https://") else "#", quote=True)


def render_standard(source, pr, versions):
    paths = {f["path"] for f in pr["files"]}
    skills = "".join(
        f"<li><code>{escape(skill)}</code> "
        + ("updated in this change" if any(p.startswith(f"skills/{skill}/") for p in paths) else "not updated here yet")
        + "</li>"
        for skill in source["skills"]
    )
    changes = wording_changes(*versions)
    items, previous = [], None
    for section, html in changes[:MAX_CHANGES]:
        if section and section != previous:
            items.append(f"<h5>{escape(section)}</h5>")
        previous = section
        items.append(f"<p>{html}</p>")
    if len(changes) > MAX_CHANGES:
        items.append(f"<p>{len(changes) - MAX_CHANGES} more changes are on GitHub.</p>")
    count = f"{len(changes)} wording change{'' if len(changes) == 1 else 's'}"
    diff = (
        f'<details open><summary>{count}</summary><div class="diff">{"".join(items)}</div></details>'
        if changes
        else "<p>No wording changes, only formatting or links.</p>"
    )
    return f"<h4>{escape(source['title'])}</h4>{diff}<p>Skills to check:</p><ul>{skills}</ul>"


def render_pending(pr, sources, versions, now):
    paths = [f["path"] for f in pr["files"]]
    body = "".join(
        render_standard(source, pr, versions[(pr["number"], source["name"])])
        for source in sources
        if f"standards/{source['name']}.md" in paths
    )
    if not body:
        skills = sorted({p.split("/")[1] for p in paths if p.startswith("skills/") and p.count("/") > 1})
        listed = ", ".join(f"<code>{escape(s)}</code>" for s in skills)
        body = f"<p>Changes these skills: {listed}</p>" if skills else "<p>Changes the sync settings.</p>"
    waited = age(pr["createdAt"], now)
    opened = "Opened today" if waited == "today" else f"Waiting {waited}"
    return f"""<article class="card">
<header><h3>{show_title(pr['title'])}</h3>{badge(*review_state(pr))}</header>
<p class="meta">{opened}</p>
{body}
<p><a class="button" href="{safe_url(pr['url'])}">Give feedback on GitHub</a></p>
</article>"""


def render_source(source, changed_on):
    states = {
        "changed": ("wait", "●", "New wording not merged"),
        "failed": ("bad", "✕", "Can’t be read"),
        "skipped": ("muted", "○", "Not synced"),
    }
    state = badge(*states.get(source["state"], ("good", "✓", "Synced")))
    note = f'<div class="meta">{escape(source["note"])}</div>' if source["note"] else ""
    skills = ", ".join(f"<code>{escape(s)}</code>" for s in source["skills"])
    return (
        f'<tr><th scope="row"><a href="{safe_url(source["link"])}">{escape(source["title"])}</a></th>'
        f"<td>{state}{note}</td><td class='date'>{show_date(changed_on) if changed_on else '–'}</td><td>{skills}</td></tr>"
    )


def render_decision(pr):
    state = badge("good", "✓", "Merged") if pr["state"] == "MERGED" else badge("muted", "○", "Closed, not merged")
    return (
        f'<li>{state} <a href="{safe_url(pr["url"])}">{show_title(pr["title"])}</a> '
        f'<span class="meta">{show_date(pr["closedAt"])}</span></li>'
    )


STYLE = """
:root{color-scheme:light dark;--bg:#f7f7f5;--card:#fff;--ink:#1c1c1a;--soft:#5c5b56;--line:#dddcd6;
--link:#1d5fb4;--good:#0b6b0b;--bad:#b02a2a;--wait:#8a5300;--del:#fbe3e3;--ins:#dff3df}
@media(prefers-color-scheme:dark){:root{--bg:#161615;--card:#20201e;--ink:#f1f0ec;--soft:#b3b1a8;--line:#3b3a36;
--link:#8ab8f5;--good:#7fd17f;--bad:#f29a9a;--wait:#f0bd62;--del:#4a2626;--ins:#1f4023}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif;overflow-wrap:break-word}
main{max-width:60rem;margin:auto;padding:2rem 1rem 4rem}
h1{font-size:1.6rem;margin:0}h2{font-size:1.2rem;margin:2.5rem 0 .75rem}h3{font-size:1.05rem;margin:0}
h4{font-size:1rem;margin:1.25rem 0 .25rem}h5{font-size:.875rem;margin:1rem 0 .25rem;color:var(--soft)}
p{margin:.5rem 0}ul{margin:.25rem 0;padding-left:1.25rem}a{color:var(--link)}
a:focus-visible,summary:focus-visible{outline:3px solid var(--link);outline-offset:2px}
code,.date{white-space:nowrap}
.meta{color:var(--soft);font-size:.875rem}
.card,.empty,.alert{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:1rem;margin-bottom:1rem}
.card header{display:flex;flex-wrap:wrap;gap:.5rem 1rem;justify-content:space-between;align-items:baseline}
.alert{border-color:var(--bad)}
.badge{font-size:.875rem;font-weight:600;white-space:nowrap}
.good{color:var(--good)}.bad{color:var(--bad)}.wait{color:var(--wait)}.muted{color:var(--soft)}
.diff{border-left:3px solid var(--line);padding-left:1rem;max-width:44rem}
summary{cursor:pointer;padding:.25rem 0}
del{background:var(--del);text-decoration:line-through}ins{background:var(--ins);text-decoration:underline}
.button{display:inline-block;margin-top:.5rem;padding:.6rem 1rem;border:1px solid var(--link);border-radius:6px;font-weight:600;text-decoration:none}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line)}
th,td{text-align:left;vertical-align:top;padding:.6rem .75rem;border-top:1px solid var(--line);font-weight:400}
thead th{font-size:.875rem;color:var(--soft)}
.decisions{list-style:none;padding:0}.decisions li{padding:.4rem 0}
@media(max-width:40rem){thead{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
table,tbody,tr,th,td{display:block}th,td{border:0;padding:.15rem .75rem}tr{border-top:1px solid var(--line);padding:.6rem 0}
tbody th{font-weight:600}td:nth-child(3)::before{content:"Last changed: "}td:nth-child(4)::before{content:"Skills: "}}
"""

# GitHub can delay or pause scheduled runs, so the page itself says when it is out of date.
SCRIPT = """
const t=document.querySelector('time');
if(Date.now()-Date.parse(t.dateTime)>6*36e5)document.getElementById('stale').hidden=false;
"""


def render(status, prs, versions, changed_on, now):
    sources = status["standards"]
    relevant = [pr for pr in prs if is_relevant(pr)]
    pending = sorted((pr for pr in relevant if pr["state"] == "OPEN"), key=lambda pr: pr["createdAt"])
    decided = sorted((pr for pr in relevant if pr["state"] != "OPEN"), key=lambda pr: pr["closedAt"], reverse=True)
    cards = "".join(render_pending(pr, sources, versions, now) for pr in pending)
    cards = cards or '<p class="empty">Nothing is waiting for review.</p>'
    rows = "".join(render_source(s, changed_on[s["name"]]) for s in sources)
    decisions = "".join(render_decision(pr) for pr in decided[:10])
    decisions = f'<ul class="decisions">{decisions}</ul>' if decisions else '<p class="empty">No decisions yet.</p>'
    checked = status["checked_at"]
    digest = base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-{digest}'">
<title>LSCS standards dashboard</title>
<style>{STYLE}</style>
</head>
<body>
<main>
<h1>LSCS standards</h1>
<p class="meta">Last checked <time datetime="{escape(checked, quote=True)}">{parse_time(checked).astimezone(MANILA):%b %-d, %Y, %-I:%M %p}</time> (Philippine time)</p>
<p class="alert" id="stale" role="alert" hidden>This page may be out of date. The hourly check has not run for more than 6 hours.</p>
<section aria-labelledby="pending"><h2 id="pending">Waiting for review ({len(pending)})</h2>{cards}</section>
<section aria-labelledby="sources"><h2 id="sources">Standards</h2>
<table><thead><tr><th scope="col">Standard</th><th scope="col">Sync</th><th scope="col">Last changed</th><th scope="col">Skills</th></tr></thead><tbody>{rows}</tbody></table></section>
<section aria-labelledby="decided"><h2 id="decided">Recent decisions</h2>{decisions}</section>
</main>
<script>{SCRIPT}</script>
</body>
</html>
"""


def in_listed_order(status):
    """Use the order of sources.json and add the standards that did not change."""
    reported = {row["name"]: row for row in status["standards"]}
    listed = json.loads((ROOT / "standards" / "sources.json").read_text("utf-8"))
    rows = [reported.get(s["name"], {**s, "state": "ok", "note": ""}) for s in listed]
    return {**status, "standards": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("status", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--prs", type=Path)
    args = parser.parse_args()

    status = in_listed_order(json.loads(args.status.read_text("utf-8")))
    prs = json.loads(args.prs.read_text("utf-8")) if args.prs else load_prs()
    versions = {
        (pr["number"], s["name"]): read_versions(pr, s["name"])
        for pr in prs
        if pr["state"] == "OPEN" and is_relevant(pr)
        for s in status["standards"]
        if any(f["path"] == f"standards/{s['name']}.md" for f in pr["files"])
    }
    changed_on = {s["name"]: last_changed(s["name"]) for s in status["standards"]}
    args.out.mkdir(parents=True, exist_ok=True)
    page = render(status, prs, versions, changed_on, datetime.now(timezone.utc))
    (args.out / "index.html").write_text(page, "utf-8")


if __name__ == "__main__":
    main()
