#!/usr/bin/env bash
#
# Purpose: Stop the background workers named in a file, one name per line.
# Usage examples:
#   ./stop-workers.sh workers.txt
#   ./stop-workers.sh --help

set -euo pipefail

usage() {
  printf '%s\n' 'Usage: ./stop-workers.sh FILE'
}

main() {
  if [[ $# -ne 1 || "$1" == --help ]]; then
    usage
    exit 0
  fi

  local worker
  for worker in $(cat -- "$1"); do
    workerctl stop "$worker"
  done
  printf 'workers stopped\n'
}

main "$@"
