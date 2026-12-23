#!/usr/bin/env bash
# Sourced by the build image entrypoints. The image ships Bash 5.2.

count_by_extension() {
  local dir="${1:?Missing directory}"
  local -A counts=()
  local file ext
  for file in "$dir"/*.*; do
    [[ -f "$file" ]] || continue
    ext="${file##*.}"
    [[ -n "$ext" ]] || continue
    ext="${ext,,}"
    counts["$ext"]=$((${counts["$ext"]:-0} + 1))
  done
  for ext in "${!counts[@]}"; do
    printf '%s=%s\n' "$ext" "${counts[$ext]}"
  done
}
