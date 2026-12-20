#!/usr/bin/env python3
"""Copy the LSCS standards from Google Docs into standards/*.md.

Reads standards/sources.json. Each link leads to a Google Doc, which must be
shared as "anyone with the link can view". A Doc that can't be read, or that
suddenly lost most of its text, is reported and its existing copy is left alone.
To leave one out for now, give it a "skip" reason.

Usage: python3 scripts/sync_standards.py [--summary FILE] [--status FILE]
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_URL = "https://docs.google.com/document/d/{}/export?format=md"
SHARE_HINT = "check that it is shared as 'anyone with the link can view'"


def request(url):
    # animo.li rejects Python's default client name.
    return urllib.request.Request(url, headers={"User-Agent": "lscs-standards-sync"})


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def find_doc_id(link):
    """Return the Google Doc id a link points to. Only Google Docs are accepted."""
    if not link.startswith("https://"):
        raise ValueError("the link must start with https://")
    if not link.startswith("https://docs.google.com/"):
        try:
            urllib.request.build_opener(NoRedirect).open(request(link), timeout=30).close()
            link = ""  # a normal page, not a redirect
        except urllib.error.HTTPError as response:
            link = response.headers.get("Location") or ""
            if not link:
                raise ValueError(f"the link returned an error ({response.code})") from response
    match = re.match(r"https://docs\.google\.com/document/d/([A-Za-z0-9_-]+)", link)
    if not match:
        raise ValueError("the link does not lead to a Google Doc")
    return match[1]


def fetch(link):
    doc_id = find_doc_id(link)
    try:
        response = urllib.request.urlopen(request(EXPORT_URL.format(doc_id)), timeout=30)
    except urllib.error.HTTPError as error:
        raise ValueError(f"Google returned {error.code}; {SHARE_HINT}") from error
    with response:
        if response.headers.get_content_type() not in ("text/markdown", "text/x-markdown"):
            raise ValueError(f"Google returned a web page, not the text; {SHARE_HINT}")
        text = response.read().decode("utf-8")
    return f"<!-- Copied from {link} (Google Doc {doc_id}). Edit the Doc, not this file. -->\n\n{text}"


def clean(text):
    """Drop embedded images and trailing spaces so diffs show only wording."""
    text = re.sub(r"^\[image\d+\]: <data:image/[^>]*>[ \t]*\n?", "", text, flags=re.M)
    text = re.sub(r"!\[[^\]]*\]\[image\d+\]", "", text)
    text = re.sub(r"[ \t]+$", "", text.replace("\r\n", "\n"), flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def sync(root=ROOT, fetch=fetch):
    folder = root / "standards"
    changed, skipped, failed = [], [], []
    for source in json.loads((folder / "sources.json").read_text("utf-8")):
        if source.get("skip"):
            skipped.append(source)
            continue
        path = folder / f"{source['name']}.md"
        old = path.read_text("utf-8") if path.exists() else ""
        try:
            new = clean(fetch(source["link"]))
            if len(new) < 200 or len(new) < len(old) / 2:
                raise ValueError("most of the text is gone; check the Doc before syncing")
        except (OSError, ValueError) as error:
            failed.append((source, error))
            continue
        if new != old:
            path.write_text(new, "utf-8")
            changed.append(source)
    return changed, skipped, failed


def status(changed, skipped, failed):
    """What the dashboard and the Discord alert need to know about this run."""
    rows = [{**source, "state": "changed", "note": ""} for source in changed]
    rows += [{**source, "state": "skipped", "note": source["skip"]} for source in skipped]
    rows += [{**source, "state": "failed", "note": str(error)} for source, error in failed]
    checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return {"checked_at": checked_at, "standards": rows}


def summarize(changed):
    if not changed:
        return (
            "The Google Docs now match `dev` again, so there is no new wording here.\n"
            "Close this PR unless it has other changes you want to keep.\n"
        )
    lines = ["## Summary", "The standards below changed in Google Docs.", ""]
    for source in changed:
        skills = ", ".join(f"`{name}`" for name in source["skills"])
        lines.append(f"- [ ] **{source['title']}**: check {skills}")
    lines += [
        "",
        "## Before merging",
        "- [ ] The wording changes are intended and approved by the standard's owner.",
        "- [ ] The skills listed above still match. Update them in this PR if not.",
        "",
        "Do not edit `standards/*.md` by hand. Change the Google Doc instead.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--summary", type=Path, help="write the PR text here")
    parser.add_argument("--status", type=Path, help="write the result here as JSON")
    args = parser.parse_args()

    changed, skipped, failed = sync()
    for source in changed:
        print(f"changed: {source['title']}")
    for source in skipped:
        print(f"skipped: {source['title']} ({source['skip']})")
    for source, error in failed:
        print(f"FAILED: {source['title']}: {error}", file=sys.stderr)
    if not changed:
        print("no changes")
    if args.status:
        args.status.write_text(json.dumps(status(changed, skipped, failed), indent=2), "utf-8")
    if args.summary:
        args.summary.write_text(summarize(changed), "utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
