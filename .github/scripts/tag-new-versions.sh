#!/usr/bin/env bash
# tag-new-versions.sh — tag each package version this commit declares that has
# no release tag yet, as <id>@<version>: what check-versions.sh reports as a
# new version or not released yet. CI runs it on main after every check passed,
# so merging a version bump releases it; the application then builds the
# signed bundle from the tag and publishes it once its owner approves signing.
# An existing tag is never moved: a released version never changes.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
head="$(git rev-parse HEAD)"
git fetch --quiet --tags origin

report="$(.github/scripts/check-versions.sh)" # a version error fails the job before any tag
pins="$(grep -E '^[a-z][a-z0-9-]*@[^:]+: (new version|not released yet)' <<<"$report" | cut -d: -f1 || true)"
if [ -z "$pins" ]; then
  echo "No new package version on ${head:0:7}."
  exit 0
fi

# Annotated tags need a tagger; this is the Actions bot's.
export GIT_COMMITTER_NAME="github-actions[bot]"
export GIT_COMMITTER_EMAIL="41898282+github-actions[bot]@users.noreply.github.com"
for pin in $pins; do
  if git rev-parse -q --verify "refs/tags/$pin" >/dev/null; then
    echo "= $pin is already tagged"
    continue
  fi
  git tag -a "$pin" -m "$pin" "$head"
  git push --quiet origin "refs/tags/$pin"
  echo "✓ tagged $pin at ${head:0:7}"
done
