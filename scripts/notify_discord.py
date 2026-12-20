#!/usr/bin/env python3
"""Post a sync result to Discord.

Reads the webhook address from DISCORD_WEBHOOK_URL. Anyone with that address can
post to the channel, so it is a secret and is never printed. Without it, nothing
is sent.

Usage:
  notify_discord.py STATUS_FILE --pr URL --action opened|updated --dashboard URL
  notify_discord.py STATUS_FILE --problems --dashboard URL
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def change_message(standards, pr, action, dashboard):
    changed = [s for s in standards if s["state"] == "changed"]
    if changed:
        lines = [f"- **{s['title']}**: check {', '.join(s['skills'])}" for s in changed]
    else:
        lines = ["The Google Docs match the repository again. The pull request can be closed."]
    title = "A standard changed" if action == "opened" else "A pending change was updated"
    return message(title, lines + ["", f"[Review on GitHub]({pr}) · [Dashboard]({dashboard})"])


def problem_message(standards, dashboard):
    lines = [f"- **{s['title']}**: {s['note']}" for s in standards if s["state"] == "failed"]
    if not lines:
        return None
    return message("A standard could not be synced", lines + ["", f"[Dashboard]({dashboard})"])


def message(title, lines):
    return {
        "embeds": [{"title": title, "description": "\n".join(lines)[:4000]}],
        "allowed_mentions": {"parse": []},  # never ping @everyone
    }


def send(webhook, payload):
    request = urllib.request.Request(
        webhook,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "lscs-standards-sync"},
    )
    urllib.request.urlopen(request, timeout=15).close()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("status", type=Path)
    parser.add_argument("--pr")
    parser.add_argument("--action", choices=["opened", "updated"])
    parser.add_argument("--problems", action="store_true")
    parser.add_argument("--dashboard", required=True)
    args = parser.parse_args()

    standards = json.loads(args.status.read_text("utf-8"))["standards"]
    if args.problems:
        payload = problem_message(standards, args.dashboard)
    else:
        payload = change_message(standards, args.pr, args.action, args.dashboard)
    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "")
    if not payload:
        print("Nothing to report.")
    elif not webhook:
        print("DISCORD_WEBHOOK_URL is not set, so no alert was sent.")
    else:
        try:
            send(webhook, payload)
        except (OSError, ValueError) as error:
            # The error text can contain the webhook address, so print only its kind.
            code = error.code if isinstance(error, urllib.error.HTTPError) else ""
            print(f"Discord alert failed: {type(error).__name__} {code}", file=sys.stderr)
            return 1
        print("Discord alert sent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
