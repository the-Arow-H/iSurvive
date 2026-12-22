#!/usr/bin/env bash
# Tag the current commit and push the tag to BOTH hosts, with a same-SHA parity gate.
#
# Remote convention (D1 fix; matches house mirror_git.sh):
#   github = public GitHub  (the-Arow-H/iSurvive)
#   origin = Cursor Origin  (private/internal mirror)
# Override names only if your clone differs: GITHUB_REMOTE=... ORIGIN_REMOTE=...
#
# Usage: scripts/push-tag-dual-host.sh [--dry-run] <tag>
#   --dry-run  run read-only checks, print every mutating command, change nothing.
#
# Never force-pushes. Human run only; publishing needs Sir's stamp (H-01..H-04).
set -euo pipefail

GITHUB_REMOTE="${GITHUB_REMOTE:-github}"
ORIGIN_REMOTE="${ORIGIN_REMOTE:-origin}"
PARITY_BRANCH="${PARITY_BRANCH:-main}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY_RUN=0
TAG=""

usage() {
  echo "usage: $0 [--dry-run] <tag>" >&2
}

die() {
  echo "error: $1" >&2
  exit "${2:-1}"
}

run() {
  if (( DRY_RUN )); then
    printf '[dry-run] '
    printf '%q ' "$@"
    printf '\n'
  else
    "$@"
  fi
}

while (( $# )); do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    -h|--help) usage; exit 0 ;;
    -*) usage; die "unknown option: $1" 2 ;;
    *)
      [[ -z "$TAG" ]] || { usage; die "only one tag allowed" 2; }
      TAG="$1"
      ;;
  esac
  shift
done

[[ -n "$TAG" ]] || { usage; exit 2; }
git check-ref-format "refs/tags/$TAG" || die "invalid tag name: $TAG" 2

for name in "$GITHUB_REMOTE" "$ORIGIN_REMOTE"; do
  [[ "$name" =~ ^[A-Za-z0-9_][A-Za-z0-9._-]*$ ]] || die "invalid remote name: $name" 2
done
[[ "$GITHUB_REMOTE" != "$ORIGIN_REMOTE" ]] || die "GITHUB_REMOTE and ORIGIN_REMOTE must differ" 2

GITHUB_URL="$(git remote get-url "$GITHUB_REMOTE" 2>/dev/null)" \
  || die "remote '$GITHUB_REMOTE' (public GitHub) is not configured" 2
ORIGIN_URL="$(git remote get-url "$ORIGIN_REMOTE" 2>/dev/null)" \
  || die "remote '$ORIGIN_REMOTE' (Cursor Origin) is not configured" 2

if git rev-parse -q --verify "refs/tags/$TAG" >/dev/null; then
  die "tag $TAG already exists locally" 1
fi

# Parity gate BEFORE tagging: both hosts must already agree on the branch.
if ! python3 "$SCRIPT_DIR/verify_dual_host_parity.py" \
    --github-url "$GITHUB_URL" --origin-url "$ORIGIN_URL" --branch "$PARITY_BRANCH"; then
  die "dual-host parity check failed before tagging; nothing was tagged or pushed" 1
fi

run git tag -a "$TAG" -m "iSurvive $TAG"
run git push "$GITHUB_REMOTE" "refs/tags/$TAG"
run git push "$ORIGIN_REMOTE" "refs/tags/$TAG"

# Parity gate AFTER pushing: branch and tags must match on both hosts.
run python3 "$SCRIPT_DIR/verify_dual_host_parity.py" \
  --github-url "$GITHUB_URL" --origin-url "$ORIGIN_URL" --branch "$PARITY_BRANCH" --check-tags
