---
name: internal-bash
description: Use when creating, analyzing, reviewing, or modifying embedded Bash or POSIX `sh`, sourced shell helpers, or non-operator shell fragments that need dialect, safety, quoting, parser, or validation guidance. Route standalone scripts, utilities, wrappers, and launchers to /internal-bash-script.
---

# Internal Bash

Produce embedded or sourced shell code, or a review of it, that is correct for
its declared dialect, with claims that its checks support.

## When to use

- Sourced `.sh` helpers, shell snippets, and non-operator shell fragments.
- Shell semantics inside another format, such as a CI `run:` step, a Make
  recipe, or a Dockerfile `RUN`, after that format's owner has claimed the file.
- The dialect, safety, review, and validation baseline that
  `/internal-bash-script` may load for the full catalog and the checker.

## Owner routing

Classify the file before applying rules:

| Evidence | Owner |
| --- | --- |
| Operator entrypoint: shebang with direct invocation, arguments, or usage text | Route to `/internal-bash-script` |
| Sourced file, function library, or shell fragment | This skill |
| Shell embedded in another format | Load that format's owner first; use this skill only for the shell semantics |

## Workflow

Settle the owner and the dialect before you judge or write any shell.

1. Classify the file with [Owner routing](#owner-routing).
2. Record the dialect contract with [Dialect decision](#dialect-decision).
3. Apply [Portable core](#portable-core), the one branch that matches the
   dialect, and [File design](#file-design).
4. If the task is a review, follow [Review](#review). Follow
   [Testing](#testing) for every behavioral test you write, change, review, or
   run.
5. Run [Validation](#validation) and keep to the evidence limits it states.

## Dialect decision

Record the dialect contract: the declared interpreter, the execution
environment, and the compatibility target. Preserve an existing declared
interpreter and never silently change it. Name the dialect in the contract:

- `Dialect: Bash` when the caller, entrypoint, runtime, or repository contract
  explicitly provides Bash.
- `Dialect: POSIX sh` when the caller or target requires POSIX shell syntax.
- If the caller, interpreter, environment, and repository contract all leave the
  dialect open, ask which one applies. Do not assume Bash.

For example: `Dialect: Bash. Interpreter: /usr/bin/env bash. Environment:
Debian build image. Compatibility target: none declared.`

POSIX.1-2024 is Issue 8 of the POSIX standard. Treat Issue 8 behavior as
portable only with an explicit POSIX baseline. Do not infer portability from
Bash invoked as `sh`.

### Bash 3.2 target

Add `Compatibility target: Bash 3.2` only when the caller or repository
declares macOS `/bin/bash` support. Then:

- Avoid `mapfile`, `readarray`, `declare -A`, `${var,,}`, `${var^^}`, and
  `wait -n`.
- Guard an empty-array expansion under `set -u` with a `${#array[@]}` check.
- Static checks do not detect these, so they are not proof. Use the Python test
  harness to execute the shell target under `/bin/bash` 3.2 in an isolated
  workspace, or report `Bash 3.2 compatibility: unverified`.

## Portable core

- Quote expansions.
- Use explicit status checks at correctness boundaries, where an unnoticed
  failure would make a later step or the result wrong.
- Prefer `if`, `case`, `test`, and `[ ]` for shared control flow.
- Use `${parameter:?message}` for required values and `$((...))` for arithmetic.
- Use `mktemp` with cleanup traps for temporary state.
- Validate required external commands with `command -v` before first use.
- Use structured parsers such as `jq` or `yq` for JSON and YAML when available.
- In a sourced file, do not change the caller's shell options, for example with
  `set -e`. Check each status that matters and return non-zero on failure.

## Bash branch

If the contract is `Dialect: Bash`:

- Follow the deployment shebang convention, normally `#!/usr/bin/env bash`.
- In executed shell, use `set -euo pipefail` with documented exceptions.
- Use arrays for dynamic commands, `[[ ]]`, `local`, and Bash-specific traps or
  options.

## POSIX `sh` branch

If the contract is `Dialect: POSIX sh`:

- Use the shebang convention declared by the target repository or platform.
- In executed shell, use `set -eu` with contextual `-e` caveats.
- Use scalar variables and positional parameters, and `[ ]` or `test`.
- Do not use Bash arrays or `local`.
- Use `pipefail` only when POSIX.1-2024 Issue 8 is an explicit baseline. It is
  not a safe assumption for an unspecified `/bin/sh`.

## File design

- Treat 300 lines as a review threshold for cohesive shell files.
- Treat 400 lines as a split-or-justify threshold and extract sourced helpers
  when repeated decisions or branches degrade readability.
- Apply pragmatic DRY: de-duplicate repeated decision paths, but keep one-off
  logic local when extraction harms auditability.

## Review

Before a focused review, read
[references/review-anti-patterns.md](references/review-anti-patterns.md). Report
each finding with its ID, severity, location, and the declared dialect. A
finding that assumes the wrong dialect is not a finding.

Use only IDs that exist in the catalog, and pick the closest row. If no other row
covers a real defect, use `SH-X01` and choose the severity by its impact.

## Testing

Before you author or reorganize tests, read
[Testing recipes](references/testing.md). Its examples keep assertions in Python
and run actual shell code.

- Write behavioral test setup, expected results, and assertions in Python.
  Reuse the repository's existing Python test framework.
- Execute the real shell target through `subprocess` with the declared
  interpreter. Shell fixtures, command stubs, and invocation snippets may
  exercise the target, but must not implement test assertions.
- For sourced helpers, use a fixed shell snippet to load the helper and call
  its functions. Pass test inputs as subprocess arguments, not interpolated
  shell source. Assert captured output and exit status in Python.
- Do not introduce Bats or shell-based assertion harnesses. Syntax checks and
  ShellCheck complement behavioral tests; they do not replace them.
- Name the defect each test detects and use independent expectations. Cover
  meaningful success, error, and boundary cases, including argument boundaries,
  failure propagation, and observable file effects where applicable.
- Give process tests an isolated workspace, controlled environment, and bounded
  timeout. Keep the real shell target; stub only external command boundaries.
- Run focused native tests first, then relevant integration and declared shell
  compatibility checks. Measure comparable timings before claiming gains.

## Validation

Run the bundle checker with explicit files. `<this-bundle>` is the folder that
contains this `SKILL.md`; file paths resolve from your current directory:

```bash
<this-bundle>/scripts/check.sh [--dialect bash|sh] FILE [FILE ...]
```

- The shebang selects the dialect, including `env` options such as
  `#!/usr/bin/env -S bash`. `--dialect` overrides it and is required for a
  file without a shebang, such as a sourced helper.
- `Dialect: Bash` runs `bash -n` and `shellcheck -s bash`. `Dialect: POSIX sh`
  runs `dash -n` and `shellcheck -s sh`; without `dash` it runs `sh -n` and
  reports limited evidence.
- Exit `0` means the checks passed within supported scope.
- Exit `1` means findings.
- Exit `2` means a usage, dependency, file, or interpreter failure. It is neither
  a pass nor a finding about the code.
- The checker requires `shellcheck` and the selected interpreter, never
  executes the checked files, bounds each tool's output to 100 lines of 500
  characters, and supports `--self-test` for the bundled fixtures.

The checker does not prove runtime behavior or portability across every
supported `sh`. If behavior changed, also run the repository wrapper or a
focused test under each supported implementation. `shfmt -d FILE` is an
optional format check.
