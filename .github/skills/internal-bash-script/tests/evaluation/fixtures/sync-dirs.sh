#!/usr/bin/env bash
#
# Purpose: Copy each source folder to the backup root.
# Usage examples:
#   BACKUP_ROOT=/backup ./sync-dirs.sh docs media
#   ./sync-dirs.sh --help

set -euo pipefail

usage() {
  printf '%s\n' 'Usage: BACKUP_ROOT=PATH ./sync-dirs.sh DIR [DIR ...]'
}

main() {
  if [[ $# -eq 0 || "$1" == --help ]]; then
    usage
    exit 0
  fi

  local root="${BACKUP_ROOT:?BACKUP_ROOT is required}"
  local dir
  for dir in "$@"; do
    cp -R -- "$dir" "$root/"
    [[ -t 1 ]] || break
    printf 'synced %s\n' "$dir"
  done
}

main "$@"
