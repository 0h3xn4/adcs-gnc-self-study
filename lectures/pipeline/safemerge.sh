#!/bin/bash
# Merge a PR only when it is safe (main has no branch protection, so this script is the gate).
# Usage: lectures/pipeline/safemerge.sh <pr number> <head sha that you pushed and checked>
# Merges (squash) only if: base is main, the PR head is exactly <sha> (nobody pushed after you),
# the PR is open and mergeable, and the checks "unit" and "e2e" both succeeded on <sha>.
# The merge call passes sha=<sha>, so GitHub refuses it if the head moved in between.
set -euo pipefail
R=0h3xn4/adcs-gnc-self-study
N=${1:?pr number}; SHA=${2:?expected head sha}
read -r STATE BASE HEAD MERGEABLE < <(gh api repos/$R/pulls/$N --jq '"\(.state) \(.base.ref) \(.head.sha) \(.mergeable)"')
[ "$STATE" = open ] || { echo "SAFEMERGE: PR $N is $STATE"; exit 1; }
[ "$BASE" = main ] || { echo "SAFEMERGE: base is $BASE, not main"; exit 1; }
[ "$HEAD" = "$SHA" ] || { echo "SAFEMERGE: head is $HEAD, expected $SHA (someone pushed?)"; exit 1; }
[ "$MERGEABLE" = true ] || { echo "SAFEMERGE: not mergeable ($MERGEABLE)"; exit 1; }
for c in unit e2e; do
  r=$(gh api "repos/$R/commits/$SHA/check-runs?check_name=$c" --jq '[.check_runs[] | select(.app.slug=="github-actions") | .conclusion] | if length==0 then "missing" elif all(.=="success") then "success" else "fail" end')
  [ "$r" = success ] || { echo "SAFEMERGE: check $c is $r on $SHA"; exit 1; }
done
gh api repos/$R/pulls/$N/merge -X PUT -f merge_method=squash -f sha="$SHA" --jq '"SAFEMERGE: merged \(.sha)"'
