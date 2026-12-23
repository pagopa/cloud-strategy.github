#!/bin/sh
#
# Purpose: Print the used space of one folder.
# Usage examples:
#   ./disk-note.sh /var/log
#   ./disk-note.sh --help

set -eu

usage() {
  printf '%s\n' 'Usage: ./disk-note.sh PATH'
}

case "${1:-}" in
  --help)
    usage
    exit 0
    ;;
  '' | -*)
    usage >&2
    exit 1
    ;;
esac

du -sh -- "$1"
