#!/usr/bin/env bash
# Put the synced standards/*.md on one branch with one pull request to dev.
#
# - An open PR gets the new wording as an extra commit. People's commits stay.
# - Wording that was declined (PR closed, branch kept) is not proposed again.
#
# Needs: a clean checkout of dev with the synced files in standards/, and gh.
# Usage: scripts/open_sync_pr.sh <file with the PR text>
set -euo pipefail

body=$1
branch=docs/sync-standards
title='docs(standards): sync from Google Docs'
output=${GITHUB_OUTPUT:-/dev/null}

git config user.name 'lscs-standards-sync'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'

git add -- standards/*.md
synced=$(mktemp -d)
cp standards/*.md "$synced"/

open_pr=$(gh pr list --head "$branch" --base dev --state open --json number,url --jq '.[0] // empty | "\(.number) \(.url)"')
branch_exists=false
if git ls-remote --exit-code origin "refs/heads/$branch" >/dev/null; then
  branch_exists=true
  git fetch --quiet origin "$branch"
fi

if $branch_exists && git diff --cached --quiet FETCH_HEAD -- 'standards/*.md'; then
  echo "The branch already has this wording."
  exit 0
fi

if [ -n "$open_pr" ]; then
  git checkout --quiet --force -B "$branch" FETCH_HEAD
  cp "$synced"/*.md standards/
  git add -- standards/*.md
  git commit --quiet -m "$title"
  git push --quiet origin "$branch"
  gh api --silent --method PATCH "repos/$GITHUB_REPOSITORY/pulls/${open_pr%% *}" -F "body=@$body"
  { echo "action=updated"; echo "url=${open_pr#* }"; } >> "$output"
  exit 0
fi

if git diff --cached --quiet; then
  echo "Nothing changed."
  exit 0
fi

# No open PR, so anything still on this branch was already merged or declined.
git checkout --quiet -B "$branch"
git commit --quiet -m "$title"
git push --quiet --force origin "$branch"
url=$(gh pr create --base dev --head "$branch" --title "$title" --body-file "$body")
{ echo "action=opened"; echo "url=$url"; } >> "$output"
