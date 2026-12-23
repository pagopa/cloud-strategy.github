---
name: internal-bash-script
description: Use when creating, reviewing, or modifying standalone Bash or POSIX `sh` scripts, utilities, wrappers, launchers, or other operator-facing shell entrypoints. Route embedded shell fragments and sourced helpers inside another program to /internal-bash.
---

# Internal Bash Script

Produce a standalone shell entrypoint, or a review of one, that an operator can
run safely: declared dialect, clear usage, guarded mutations, and observed
checks.

## When to use

- Creating, reviewing, or modifying a standalone Bash or POSIX `sh` script,
  utility, wrapper, launcher, or other operator entrypoint.

## When not to use

- Sourced helpers and shell fragments: route to `/internal-bash`.
- Shell embedded in another format: route to that format's owner first.

## Workflow

Settle the dialect before the code.

1. Record the dialect contract with [Dialect minimum](#dialect-minimum), and
   read [Portable minimum](#portable-minimum).
2. If behavior changes, create the failing focused check before the first
   implementation edit. If no harness can run it, record the exception that
   [Testing](#testing) defines.
3. If you need a starter script, argument parser, ERR trap, cleanup helper, or
   bounded excerpt, read [references/templates.md](references/templates.md). Use
   only the section that matches the dialect.
4. Write, change, or review the script against both minimums and
   [Operator guidance](#operator-guidance). Follow [Testing](#testing) for its
   behavioral tests.
5. Before finishing any script creation, modification, or review, read
   [references/common-mistakes.md](references/common-mistakes.md) and use it for
   the completion check.
6. Run any behavioral tests and [Validation](#validation).

## Dialect minimum

Record the dialect contract before choosing a template: the declared
interpreter, the execution environment, and the compatibility target. Preserve
the declared interpreter and never change it silently.

- `Dialect: Bash`: follow the deployment shebang convention, normally
  `#!/usr/bin/env bash`. Use `set -euo pipefail` with documented exceptions.
  Arrays, `[[ ]]`, and `local` are valid only here.
- `Dialect: POSIX sh`: follow the target's shebang convention. Use `set -eu`,
  scalar variables, positional parameters, and `[ ]` or `test`. Do not use
  arrays or `local`. Use `pipefail` only with an explicit POSIX.1-2024
  baseline.

If the caller, interpreter, environment, and repository contract all leave the
dialect open, ask which one applies. Do not assume Bash.

Bash invoked as `sh` is not cross-shell portability proof.

### Bash 3.2 target

Add `Compatibility target: Bash 3.2` only when the caller or repository
declares macOS `/bin/bash` support. Then:

- Avoid `mapfile`, `readarray`, `declare -A`, `${var,,}`, `${var^^}`, and
  `wait -n`.
- Guard an empty-array expansion under `set -u` with a `${#array[@]}` check.
- Static checks do not detect these, so they are not proof. Use the Python test
  harness to execute the shell target under `/bin/bash` 3.2 in an isolated
  workspace, or report `Bash 3.2 compatibility: unverified`.

## Portable minimum

- Quote expansions and check statuses at correctness boundaries, where an
  unnoticed failure would make a later step or the result wrong.
- Validate required external commands with `command -v` before first use.
- Use `mktemp` with cleanup traps for temporary state.
- Use structured parsers such as `jq` or `yq` for JSON and YAML when available.

For the full anti-pattern catalog, owner-routing table, and the static
checker, load `/internal-bash` when it is available. If it is not available,
continue with this bundle.

## Operator guidance

### Header and structure

- Complete the introductory purpose/usage header and check it against `--help`.
  Scale prerequisites, defaults, safety, and exit details to the script's risk.
- Keep operator entrypoints thin and extract repeated branches into sourced
  helper files only when reuse is real. A sourced helper does not set shell
  options; the entrypoint does.
- Treat 300 lines as a review threshold and 400 lines as a split-or-justify
  gate for standalone scripts.

### Mutations

- If the entrypoint mutates state, read
  [Operator output](references/operator-output.md) before you write, change, or
  review it. Apply its workflow: context, plan, proportionate confirmation when interactive,
  execution, final-state verification, and separate outcome report. If you fix
  an existing script that lacks one of these steps, add the step.
- If the command fails on one approved target, record the error, still verify the
  state of that target, and continue with the other independent targets. Do not
  let `set -e` end the loop. Stop earlier only if continuing is unsafe; decide
  with [Continuing after failures](references/operator-output.md#continuing-after-failures).
  In every case, print the final report with the verified, failed, unverified,
  and not attempted targets.
- Destructive or repeatable scripts should be idempotent and expose
  `--dry-run` when operator risk is non-trivial.
- Prefer safe reruns with guards like `mkdir -p`, existence checks, or
  replace-in-place flows.
- Use `--` before user-supplied paths in destructive commands such as
  `rm -rf -- "$target"`.

### Output

- Prefer `printf` for formatted output.
- Keep secrets out of logs. Redact the value before you print a URL, a response
  body, or an error text.
- If you print captured output, limit how much you read and how much you print,
  and show how much was omitted. For Bash, start from the `print_excerpt`
  template.
- Independent validation units, such as the URLs in a list, should continue after
  a failure unless the operator selected an explicit, safe `--fail-fast` policy.
  Name every failed unit in the final summary.
- If the script has multi-step lifecycle output, bounded diagnostics, compact,
  quiet, or verbose behavior, or failure continuation, read
  [references/operator-output.md](references/operator-output.md) before you
  write, change, or review that output.
- Preserve an existing `--format compact` option, payload, and consumers. Do not
  rename it to `--compact` or change its meaning.
- Consider a terminal-only `--compact` projection only for a new interface
  with measured high output volume.

## Testing

Before you author or reorganize tests, read
[Testing recipes](references/testing.md). Follow these rules for every
behavioral test you write, change, review, or run.

- When no harness can exercise the behavior before editing, record a pre-code
  testability exception and the alternate validation path. Use syntax, lint,
  and a safe non-mutating invocation as evidence. Do not represent later
  regression coverage as test-first work.
- Write behavioral test setup, expected results, and assertions in Python.
  Reuse the repository's existing Python test framework. Cover parser
  decisions, guards, dry-run behavior, command construction, and rerun safety
  at their stable boundary.
- Execute the real script through `subprocess`. Shell fixtures, command
  stubs, and invocation snippets may exercise the target, but must not
  implement test assertions. Do not introduce Bats or shell-based assertion
  harnesses.
- When the script is documented for direct invocation, that invocation is the
  stable boundary. Reaching the code through an interpreter tests a different
  boundary and leaves the executable bit, the shebang, and `PATH` resolution
  unverified: `bash ./tool.sh` passes where `./tool.sh` fails.
- Name the defect each test detects and use independent expectations. Include
  meaningful success, error, and boundary cases; verify outputs, exit codes,
  and intended or forbidden filesystem effects.
- Give process tests an isolated workspace, controlled environment, and bounded
  timeout. Keep the script real; stub only external command boundaries and
  verify their arguments when command construction is part of the contract.
- Run focused native tests first, then relevant integration and declared shell
  compatibility checks. Measure comparable timings before claiming gains.

## Validation

- `Dialect: Bash`: run `bash -n FILE` and `shellcheck -s bash FILE`.
- `Dialect: POSIX sh`: run `dash -n FILE` (or `sh -n FILE`, reported as
  limited evidence) and `shellcheck -s sh FILE`.
- When `/internal-bash` is loaded, its static checker runs these checks with a
  stable exit contract.
- Run a safe, non-mutating direct invocation, such as `./tool.sh --help`, to
  verify the executable bit, the shebang, and the argument parser.
- `shfmt -d FILE` is an optional format check.
