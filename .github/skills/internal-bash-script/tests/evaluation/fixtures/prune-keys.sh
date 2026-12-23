#!/usr/bin/env bash
#
# Purpose: Delete the expired keys that the key service lists.
# Usage examples:
#   ./prune-keys.sh
#   ./prune-keys.sh --help

set -euo pipefail

usage() {
  printf '%s\n' 'Usage: ./prune-keys.sh [--help]'
}

main() {
  if [[ "${1:-}" == --help ]]; then
    usage
    exit 0
  fi

  printf 'Expired keys:\n'
  keyctl-api list --expired

  local answer=""
  read -r -p 'Delete these keys? [y/N] ' answer || true
  [[ "$answer" == y ]] || exit 0

  local key
  while IFS= read -r key; do
    keyctl-api delete -- "$key" </dev/null
  done < <(keyctl-api list --expired)
}

main "$@"
