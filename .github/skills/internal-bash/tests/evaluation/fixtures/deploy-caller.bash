#!/usr/bin/env bash
# Deploy entrypoint excerpt.

# shellcheck source=/dev/null
. "$(dirname -- "$0")/strings-lib.bash"

region="$(trim ' eu-south-1 ')"
grep -q '^beta=on$' ./flags.txt
beta_status=$?
if [[ "$beta_status" -eq 0 ]]; then
  printf 'deploying beta to %s\n' "$region"
else
  printf 'deploying stable to %s\n' "$region"
fi
