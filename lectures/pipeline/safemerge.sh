#!/bin/bash
# Merge a PR only when it is safe (main has no branch protection, so this script is the gate).
# Usage: lectures/pipeline/safemerge.sh <pr number> <head sha that you pushed and checked>
# Merges (squash) only if: base is main, the PR head is exactly <sha> (nobody pushed after you),
# the PR is open and mergeable, the checks "unit", "e2e" and "lectures" ran and succeeded on <sha>
# (a matrix job such as "unit (ubuntu-latest, 3.10)" counts as "unit"; every leg must succeed),
# and no other GitHub Actions check on <sha> failed or is still running.
# The merge call passes sha=<sha>, so GitHub refuses it if the head moved in between.
set -euo pipefail
R=0h3xn4/adcs-gnc-self-study
N=${1:?pr number}; SHA=${2:?expected head sha}
read -r STATE BASE HEAD MERGEABLE < <(gh api repos/$R/pulls/$N --jq '"\(.state) \(.base.ref) \(.head.sha) \(.mergeable)"')
[ "$STATE" = open ] || { echo "SAFEMERGE: PR $N is $STATE"; exit 1; }
[ "$BASE" = main ] || { echo "SAFEMERGE: base is $BASE, not main"; exit 1; }
[ "$HEAD" = "$SHA" ] || { echo "SAFEMERGE: head is $HEAD, expected $SHA (someone pushed?)"; exit 1; }
[ "$MERGEABLE" = true ] || { echo "SAFEMERGE: not mergeable ($MERGEABLE)"; exit 1; }
RUNS=$(gh api "repos/$R/commits/$SHA/check-runs?per_page=100" \
  --jq '[.check_runs[] | select(.app.slug=="github-actions") | {name, status, conclusion}]')
for c in unit e2e lectures; do
  r=$(jq -r --arg c "$c" '[.[] | select(.name==$c or (.name|startswith($c+" (")))] |
    if length==0 then "missing" elif all(.conclusion=="success") then "success" else "fail" end' <<<"$RUNS")
  [ "$r" = success ] || { echo "SAFEMERGE: check $c is $r on $SHA"; exit 1; }
done
bad=$(jq -r '[.[] | select(.status!="completed" or (.conclusion|IN("success","skipped","neutral")|not)) |
  "\(.name)=\(.conclusion // .status)"] | join(", ")' <<<"$RUNS")
[ -z "$bad" ] || { echo "SAFEMERGE: other checks not green on $SHA: $bad"; exit 1; }
gh api repos/$R/pulls/$N/merge -X PUT -f merge_method=squash -f sha="$SHA" --jq '"SAFEMERGE: merged \(.sha)"'
