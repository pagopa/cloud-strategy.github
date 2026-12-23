#!/usr/bin/env bash
# String helpers that the deploy entrypoints source.
set -euo pipefail

trim() {
  local text="${1-}"
  text="${text#"${text%%[![:space:]]*}"}"
  printf '%s\n' "${text%"${text##*[![:space:]]}"}"
}
