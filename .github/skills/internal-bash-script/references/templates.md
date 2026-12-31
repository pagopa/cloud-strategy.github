# Bash and POSIX `sh` Script Templates

Load this reference after dialect selection. The shebangs below are deployment
conventions; they do not change the language guarantees of the selected
dialect.

## Contents

- [Bash Minimal Template](#bash-minimal-template)
- [POSIX sh Minimal Template](#posix-sh-minimal-template)
- [Bash Argument Parsing Pattern](#bash-argument-parsing-pattern)
- [POSIX sh Argument Parsing Pattern](#posix-sh-argument-parsing-pattern)
- [Bash ERR Trap Pattern](#bash-err-trap-pattern)
- [Bash Hardening Helpers](#bash-hardening-helpers)
- [POSIX sh Cleanup Helper](#posix-sh-cleanup-helper)
- [Bash Bounded Excerpt](#bash-bounded-excerpt)

## Bash Minimal Template

```bash
#!/usr/bin/env bash
#
# Purpose: {description}
# Usage examples:
#   ./{script_name}.sh
#   ./{script_name}.sh --help
#   ./{script_name}.sh --target custom-target

set -euo pipefail

DEFAULT_TARGET="default-target"

log_info()    { printf '%s\n' "$*"; }
log_warn()    { printf '⚠️ warning · %s\n' "$*"; }
log_success() { printf '✅ passed · %s\n' "$*"; }
log_error()   { printf '❌ error · %s\n' "$*" >&2; }

main() {
  local target="$DEFAULT_TARGET"

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --target)
        [[ $# -ge 2 && "$2" != -* ]] || {
          log_error "--target requires a value"
          exit 1
        }
        target="$2"
        shift 2
        ;;
      --help) usage; exit 0 ;;
      *) log_error "Unknown option: $1"; usage >&2; exit 1 ;;
    esac
  done

  log_info "Processing $target"
  # ... logic ...
  log_success "Done"
}

usage() {
  cat <<'EOF'
Usage:
  ./{script_name}.sh [--target value]
EOF
}

main "$@"
```

## POSIX sh Minimal Template

```sh
#!/bin/sh
#
# Purpose: {description}
# Usage examples:
#   ./{script_name}.sh
#   ./{script_name}.sh --help
#   ./{script_name}.sh --target custom-target

set -eu

DEFAULT_TARGET=default-target

log_info() {
  printf '%s\n' "$*"
}

log_warn() {
  printf '⚠️ warning · %s\n' "$*"
}

log_success() {
  printf '✅ passed · %s\n' "$*"
}

log_error() {
  printf '❌ error · %s\n' "$*" >&2
}

usage() {
  cat <<'EOF'
Usage:
  ./{script_name}.sh [--target value]
EOF
}

target=$DEFAULT_TARGET
while [ "$#" -gt 0 ]; do
  case "$1" in
    --target)
      if [ "$#" -lt 2 ] || [ "${2#-}" != "$2" ]; then
        log_error "--target requires a value"
        exit 1
      fi
      target=$2
      shift 2
      ;;
    --help)
      usage
      exit 0
      ;;
    *)
      log_error "Unknown option: $1"
      usage >&2
      exit 1
      ;;
  esac
done

log_info "Processing $target"
# ... logic ...
log_success "Done"
```

## Bash Argument Parsing Pattern

```bash
DEFAULT_SCOPE="repo"
SCOPE="$DEFAULT_SCOPE"
DRY_RUN=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope)
      [[ $# -ge 2 && "$2" != -* ]] || {
        log_error "--scope requires a value"
        exit 1
      }
      SCOPE="$2"
      shift 2
      ;;
    --dry-run) DRY_RUN=true; shift ;;
    --help)   usage; exit 0 ;;
    *)        log_error "Unknown option: $1"; usage >&2; exit 1 ;;
  esac
done
```

## POSIX sh Argument Parsing Pattern

```sh
DEFAULT_SCOPE=repo
SCOPE=$DEFAULT_SCOPE
DRY_RUN=false

while [ "$#" -gt 0 ]; do
  case "$1" in
    --scope)
      if [ "$#" -lt 2 ] || [ "${2#-}" != "$2" ]; then
        log_error "--scope requires a value"
        exit 1
      fi
      SCOPE=$2
      shift 2
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    --help)
      usage
      exit 0
      ;;
    *)
      log_error "Unknown option: $1"
      usage >&2
      exit 1
      ;;
  esac
done
```

## Bash ERR Trap Pattern

```bash
set -eEuo pipefail

on_error() {
  local exit_code=$?
  log_error "Command failed at line ${1:-unknown}: ${2:-unknown} (exit ${exit_code})"
  exit "$exit_code"
}

trap 'on_error "${LINENO}" "${BASH_COMMAND}"' ERR
```

## Bash Hardening Helpers

```bash
require_command() {
  command -v "$1" >/dev/null 2>&1 || {
    log_error "Missing required command: $1"
    exit 1
  }
}

cleanup() {
  [[ -n "${TMP_DIR:-}" && -d "$TMP_DIR" ]] || return 0
  rm -rf -- "$TMP_DIR"
}

TMP_DIR="$(mktemp -d)"
trap cleanup EXIT
```

## POSIX sh Cleanup Helper

```sh
cleanup() {
  if [ -n "${TMP_DIR:-}" ] && [ -d "$TMP_DIR" ]; then
    rm -rf -- "$TMP_DIR"
  fi
}

TMP_DIR=$(mktemp -d)
trap cleanup 0
# Some shells, such as dash, skip the exit trap when a signal ends the script.
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
```

## Bash Bounded Excerpt

```bash
# Print the first 500 bytes of a small text file, hide one secret, and say what was cut.
print_excerpt() {
  local LC_ALL=C file="$1" limit=500 cover=$'\002' secret size text mask
  # Drop NUL, the cover byte, and final newlines from both, so that they still match.
  secret="$(printf '%s' "${2:-}" | LC_ALL=C tr -d '\000\002')"
  text="$(LC_ALL=C tr -d '\000\002' <"$file")"
  size="${#text}"
  text="${text:0:limit + ${#secret}}"
  # Mask at the same length first: the cut then cannot leave a part of the secret.
  mask="${secret//?/$cover}"
  text="${text//"$secret"/$mask}"
  text="${text:0:limit}"
  text="${text//"$mask"/[redacted]}"
  printf '%s\n' "${text//"$cover"/*}"
  [[ "$size" -le "$limit" ]] || printf '… omitted %s bytes\n' "$((size - limit))"
}
```
