# LSCS skills

Instructions that help AI coding agents (OpenCode, Claude Code and others) follow LSCS engineering and design standards.

> **Status: draft.** The skills are still being tested. Don't use them in a project until its Tech Lead agrees.

| Folder | What it holds |
|---|---|
| `skills/` | The skills. Each one covers a task, such as opening a PR or building a page |
| `docs/approved-ai.md` | Which AI services members may use, and what never to send them (provisional) |
| `docs/member-guide.md` | One page for members who are starting to use AI on LSCS projects |
| `templates/` | `AGENTS.md` and `opencode.json` to copy into a project |
| `standards/` | Text copies of the official manuals. **Don't edit these.** Change the Google Doc instead |
| `scripts/`, `.github/` | The sync, the Discord alert and the dashboard |

## How a standard changes

1. Its owner edits the Google Doc.
2. Within about an hour, a pull request to `dev` shows the new wording and the skills to check. Discord gets a message.
3. Someone updates those skills in the same pull request.
4. Leaders see it on the dashboard and give feedback on GitHub.
5. A qualified reviewer merges it.

**To decline a change,** close the pull request, keep its branch, and correct the Doc. The same wording won't be proposed again while the branch exists.

The dashboard is read-only. It updates when the sync runs, so a new review or merge can take about an hour to appear.

## Setting up on GitHub

1. Create the repository with `main`, `staging` and `dev`, and keep `main` as the default branch. Scheduled workflows only run from the default branch.
2. **Settings → Actions → General:** allow GitHub Actions to create and approve pull requests. An organization owner may have to allow this first.
3. **Settings → Pages:** set the source to **GitHub Actions**. On the free plan, this needs a public repository, and the page is public too.
4. **Settings → Secrets and variables → Actions:** add `DISCORD_WEBHOOK_URL`. Get it in Discord from the channel's **Edit Channel → Integrations → Webhooks**. Anyone with this address can post in the channel, so never put it in a file or chat.
5. **Protect `dev`, `staging` and `main`:** require a pull request with one approval.
6. Run **Actions → Sync standards → Run workflow** once and check the result.

Changes to the workflow file take effect once they reach `main`. The scripts and manuals are read from `dev`.

GitHub pauses scheduled workflows in a public repository after 60 days without activity. The dashboard warns when it is out of date. To restart it, open **Actions → Sync standards** and enable the workflow.

## Adding a manual

Add it to `standards/sources.json` with its link and the skills it affects. The Google Doc must be shared as **Anyone with the link can view**. To leave one out for now, add a `skip` reason.

## Working on the scripts

They need Python 3.12 or later and no packages.

```bash
python3 -m unittest discover tests     # run the tests
python3 scripts/sync_standards.py      # copy the Docs into standards/
```
