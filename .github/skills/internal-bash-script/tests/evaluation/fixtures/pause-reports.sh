#!/usr/bin/env bash
#
# Purpose: Pause the named scheduled reports before maintenance.
# Usage examples:
#   ./pause-reports.sh daily-sales web-traffic
#   ./pause-reports.sh --help

set -euo pipefail

usage() {
  printf '%s\n' 'Usage: ./pause-reports.sh REPORT [REPORT ...]'
}

main() {
  if [[ $# -eq 0 || "$1" == --help ]]; then
    usage
    exit 0
  fi

  local name
  for name in "$@"; do
    reportctl pause "$name"
  done
  printf 'done\n'
}

main "$@"
