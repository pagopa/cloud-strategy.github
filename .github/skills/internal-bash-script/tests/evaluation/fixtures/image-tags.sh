#!/usr/bin/env bash
#
# Purpose: Print the pinned image tag for each service in a list file.
# Usage examples:
#   ./image-tags.sh --file services.txt
#   ./image-tags.sh --help

set -euo pipefail

usage() {
  printf '%s\n' 'Usage: ./image-tags.sh --file PATH'
}

main() {
  local file=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --file)
        [[ $# -ge 2 && "$2" != -* ]] || { usage >&2; exit 1; }
        file="$2"
        shift 2
        ;;
      --help) usage; exit 0 ;;
      *) usage >&2; exit 1 ;;
    esac
  done
  [[ -f "$file" ]] || { usage >&2; exit 1; }

  local -A tags=([api]=1.8.2 [worker]=2.0.1)
  local -a services=()
  local service
  mapfile -t services <"$file"
  for service in "${services[@]}"; do
    printf '%s=%s\n' "${service,,}" "${tags[${service,,}]:-unknown}"
  done
}

main "$@"
