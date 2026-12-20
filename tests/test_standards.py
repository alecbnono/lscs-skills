"""Run with: python3 -m unittest discover tests"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_dashboard  # noqa: E402
import notify_discord  # noqa: E402
import sync_standards  # noqa: E402

TEXT = "hello world\n" * 100
SOURCE = {"name": "a", "title": "Manual A", "link": "https://animo.li/a", "skills": ["lscs-review"]}


class SyncTest(unittest.TestCase):
    def sync(self, old, new):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root / "standards").mkdir()
        other = {**SOURCE, "name": "b", "link": "b"}
        (root / "standards/sources.json").write_text(json.dumps([SOURCE, other]))
        (root / "standards/a.md").write_text(old)

        def fetch(link):
            if link == "b":
                return "B text " * 100
            if isinstance(new, Exception):
                raise new
            return new

        changed, _, failed = sync_standards.sync(root, fetch)
        self.assertIn("b", [s["name"] for s in changed])  # one bad Doc never blocks the others
        names = [s["name"] for s in changed], [s["name"] for s, _ in failed]
        return "a" in names[0], "a" in names[1], (root / "standards/a.md").read_text()

    def test_new_wording_is_saved(self):
        self.assertEqual(self.sync(TEXT, TEXT + "more\n"), (True, False, TEXT + "more\n"))

    def test_same_wording_is_not_a_change(self):
        self.assertEqual(self.sync(TEXT, TEXT), (False, False, TEXT))

    def test_bad_docs_keep_the_old_copy(self):
        for bad in ("hello\n" * 50, "", ValueError("private"), OSError("network")):
            with self.subTest(bad=bad):
                self.assertEqual(self.sync(TEXT, bad), (False, True, TEXT))

    def test_images_are_removed(self):
        text = "a ![][image1] b  \n\n\n\n[image1]: <data:image/png;base64,AAA>\n"
        self.assertEqual(sync_standards.clean(text), "a  b\n")

    def test_only_google_docs_links(self):
        self.assertEqual(sync_standards.find_doc_id("https://docs.google.com/document/d/a_-1/edit"), "a_-1")
        for link in ("http://animo.li/x", "https://docs.google.com/spreadsheets/d/abc"):
            with self.subTest(link=link), self.assertRaises(ValueError):
                sync_standards.find_doc_id(link)


class PullRequestTest(unittest.TestCase):
    """Runs open_sync_pr.sh against a local repository and a stand-in for gh."""

    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.tmp / "bin").mkdir()
        gh = self.tmp / "bin/gh"
        gh.write_text(
            '#!/bin/bash\necho "$1 $2" >> "$T/calls"\n'
            'case "$1 $2" in "pr list") cat "$T/open" 2>/dev/null;; '
            '"pr create") echo "7 https://x/7" > "$T/open"; echo https://x/7;; esac\nexit 0\n'
        )
        gh.chmod(0o755)
        (self.tmp / "body").write_text("text")
        self.env = {
            "PATH": f"{self.tmp / 'bin'}:{os.environ['PATH']}",
            "HOME": str(self.tmp),
            "T": str(self.tmp),
            "GITHUB_REPOSITORY": "o/r",
            "GITHUB_OUTPUT": str(self.tmp / "output"),
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        self.git(self.tmp, "init", "-q", "--bare", "-b", "dev", "origin.git")
        self.person_commits("dev", "standards/a.md", "one")

    def git(self, where, *args):
        return subprocess.run(
            ["git", "-c", "user.name=P", "-c", "user.email=p@example.com", *args],
            cwd=where, env=self.env, check=True, capture_output=True, text=True,
        ).stdout.strip()

    def clone(self, branch):
        folder = Path(tempfile.mkdtemp(dir=self.tmp))
        self.git(folder, "clone", "-q", str(self.tmp / "origin.git"), ".")
        if self.git(folder, "branch", "-r"):
            self.git(folder, "checkout", "-q", branch)
        else:
            self.git(folder, "checkout", "-q", "-B", branch)
        return folder

    def person_commits(self, branch, path, text):
        folder = self.clone(branch)
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_text(text)
        self.git(folder, "add", ".")
        self.git(folder, "commit", "-qm", "by a person")
        self.git(folder, "push", "-q", "origin", f"HEAD:{branch}")

    def sync(self, text):
        folder = self.clone("dev")
        (folder / "standards/a.md").write_text(text)
        (self.tmp / "output").write_text("")
        result = subprocess.run(
            [ROOT / "scripts/open_sync_pr.sh", self.tmp / "body"],
            cwd=folder, env=self.env, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return (self.tmp / "output").read_text().split("\n")[0]

    def proposed(self, path="standards/a.md"):
        return self.git(self.tmp / "origin.git", "show", f"docs/sync-standards:{path}")

    def test_life_of_a_change(self):
        self.assertEqual(self.sync("one"), "")
        self.assertEqual(self.sync("two"), "action=opened")
        self.assertEqual(self.sync("two"), "")
        self.person_commits("docs/sync-standards", "skills/x.md", "a person's edit")
        self.assertEqual(self.sync("three"), "action=updated")
        self.assertEqual(self.proposed(), "three")
        self.assertEqual(self.proposed("skills/x.md"), "a person's edit")
        self.assertEqual(self.sync("one"), "action=updated")  # the Doc was changed back
        self.assertEqual(self.proposed(), "one")
        self.assertEqual(self.git(self.tmp / "origin.git", "show", "dev:standards/a.md"), "one")

    def test_declined_wording_is_not_proposed_again(self):
        self.sync("two")
        (self.tmp / "open").unlink()
        self.assertEqual(self.sync("two"), "")
        self.assertEqual(self.sync("three"), "action=opened")


class DashboardTest(unittest.TestCase):
    now = datetime(2026, 12, 20, tzinfo=timezone.utc)

    def pr(self, **changes):
        return {
            "number": 1, "title": "t", "url": "https://github.com/o/r/pull/1", "state": "OPEN",
            "isDraft": False, "isCrossRepository": False, "closedAt": None,
            "createdAt": (self.now - timedelta(days=3)).isoformat(),
            "files": [{"path": "standards/a.md"}], "reviewDecision": "", "latestReviews": [],
            "headRefOid": "0" * 40, **changes,
        }

    def page(self, pr, old="Old rule\n", new="New rule\n"):
        status = {"checked_at": self.now.isoformat(), "standards": [{**SOURCE, "state": "ok", "note": ""}]}
        return build_dashboard.render(status, [pr], {(1, "a"): (old, new)}, {"a": None}, self.now)

    def test_shows_waiting_changes(self):
        page = self.page(self.pr())
        for text in ("<del>Old</del> <ins>New</ins> rule", "Waiting 3 days", "Needs review", "not updated here yet"):
            self.assertIn(text, page)

    def test_escapes_untrusted_text(self):
        attack = '<script>alert(1)</script><img src=x onerror="alert(1)">'
        page = self.page(self.pr(title=attack, url="javascript:alert(1)"), new=attack)
        self.assertEqual(page.count("<script>"), 1)  # only the page's own script
        self.assertNotIn("<img", page)
        self.assertNotIn("javascript:", page)

    def test_ignores_forks_and_unrelated_changes(self):
        for pr in (self.pr(isCrossRepository=True), self.pr(files=[{"path": "README.md"}])):
            self.assertIn("Nothing is waiting for review", self.page(pr))

    def test_only_members_reviews_count(self):
        def state(association, **changes):
            review = {"state": "APPROVED", "authorAssociation": association}
            return build_dashboard.review_state(self.pr(latestReviews=[review], **changes))[2]

        self.assertEqual(state("MEMBER"), "Approved, ready to merge")
        self.assertEqual(state("NONE"), "Needs review")
        self.assertEqual(state("MEMBER", reviewDecision="CHANGES_REQUESTED"), "Changes requested")


class DiscordTest(unittest.TestCase):
    def test_posts_without_pinging_anyone(self):
        received = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                received.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(204)
                self.end_headers()

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.handle_request, daemon=True).start()
        standards = [{**SOURCE, "state": "changed", "note": ""}]
        payload = notify_discord.change_message(standards, "https://x/7", "opened", "https://d/")
        notify_discord.send(f"http://127.0.0.1:{server.server_port}/secret", payload)
        server.server_close()
        self.assertEqual(received[0]["allowed_mentions"], {"parse": []})
        self.assertIn("**Manual A**: check lscs-review", received[0]["embeds"][0]["description"])

    def test_no_problems_means_no_message(self):
        self.assertIsNone(notify_discord.problem_message([{**SOURCE, "state": "ok", "note": ""}], "https://d/"))

    def test_webhook_address_is_never_printed(self):
        with tempfile.TemporaryDirectory() as folder:
            status = Path(folder, "status.json")
            status.write_text(json.dumps({"standards": [{**SOURCE, "state": "failed", "note": "n"}]}))
            for address in ("http://127.0.0.1:1/SECRET", "not a url SECRET"):
                result = subprocess.run(
                    [sys.executable, ROOT / "scripts/notify_discord.py", status, "--problems", "--dashboard", "https://d/"],
                    env={**os.environ, "DISCORD_WEBHOOK_URL": address}, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 1)
                self.assertNotIn("SECRET", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
