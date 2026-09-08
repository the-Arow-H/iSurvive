#!/usr/bin/env bash
set -euo pipefail
# Push an annotated tag to GitHub (`github`) and Origin (`origin`).
# Same SHA on both remotes is required.
TAG="${1:-}"
if [[ -z "$TAG" ]]; then
  echo "usage: $0 <tag>" >&2
  exit 2
fi

github_remote=github
origin_remote=origin
if git remote get-url github >/dev/null 2>&1; then
  github_remote=github
elif git remote get-url origin >/dev/null 2>&1 && git remote get-url origin | grep -q github.com; then
  github_remote=origin
fi
if git remote get-url origin >/dev/null 2>&1 && git remote get-url origin | grep -q origin.cursor.com; then
  origin_remote=origin
elif git remote get-url origin-host >/dev/null 2>&1; then
  origin_remote=origin-host
fi

git tag -a "$TAG" -m "iSurvive $TAG"
git push "$github_remote" "$TAG"
git push "$origin_remote" "$TAG"
python -m isurvive verify-host
