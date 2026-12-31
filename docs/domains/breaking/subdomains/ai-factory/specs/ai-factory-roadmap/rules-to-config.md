---
status: proposed
---

# Rules To Move Into Configuration

This inventory lists the rules in the language skills whose measurable part can move into
configuration, after proof. No skill has changed. Configuration exists only in the
[trial branches](#trial-results). The
[roadmap](spec.md#decisions) owns the decisions. D19 says where the rules live, and D16
says when a rule can leave a skill.

## Where Each Part Lives

Accepted by the user with D19:

| Part | Does | Does not |
| --- | --- | --- |
| Native configuration in each repository, such as `pyproject.toml`, `.shellcheckrc`, and `.tflint.hcl` | Holds the rules. The editor, pre-commit, and CI read the same file | Depend on a skill |
| Pre-commit | Runs the fast checks on files, with pinned tool versions | Contain rules in its arguments, run slow tests, or replace CI. A person can skip it with `--no-verify` |
| CI | Runs the same hooks on all files, then the full [verify command](setup-skill.md#verify-command): types, policies, tests, and builds, with the dependencies of the project. Required checks block the merge (D4) | Use a second set of rules |
| [Setup skill](setup-skill.md) | Holds the templates and the script that installs and proves them | Run the daily checks |
| Language skills | Keep the judgment | Hold rules, checkers, or tool configuration |

If the rules stay inside a skill, they run only when an agent loads that skill. A person
and CI do not get them. Two copies also drift: `internal-markdown` enables 5 Markdown
rules, and the root configuration enables almost all of them.

Two runners with different rules cause the same problem. Today pre-commit sets
`--severity=warning` for ShellCheck and skips the skills. `validate-code.sh` checks the
skills at the default severity. Ruff also has rules in the hook arguments. The first step
must align these paths, not add a third one.

## How To Read The Tables

Each table covers every skill of the language, with the references and the lists of common
mistakes.

| Mark | Meaning |
| --- | --- |
| Tool | An existing rule finds it |
| Partial | A tool finds some cases, or needs settings for each project |
| Custom | No rule found. It needs a small check of our own |
| CI | It needs the installed project, so it runs in CI |
| Skill | It needs judgment, so it stays in the skill |

## Python

Source: `internal-python`, `internal-python-project`, `internal-python-script`.

| Rule in the skills | Mark | Tool and rule |
| --- | --- | --- |
| Mutable default arguments | Tool | Ruff `B006` |
| Bare or broad `except`, hidden failure | Tool | Ruff `E722`, `BLE001`, `S110`, `S112` |
| Lost cause when an error is raised again | Tool | Ruff `B904` |
| `os.system()`, `shell=True` | Tool | Ruff `S602`, `S604`, `S605` |
| `subprocess.run` without a check of the result | Tool | Ruff `PLW1510` |
| `eval()`, `exec()`, `pickle` | Tool | Ruff `S307`, `S102`, `S301` |
| Request without a timeout | Tool | Ruff `S113` |
| Type hints on public signatures | Tool | Ruff `ANN001`, `ANN002`, `ANN003`, `ANN201`. Pyright finds wrong types |
| Suppression without a code, or without use | Tool | Ruff `PGH003`, `PGH004`, `RUF100` |
| Suppression without a written reason | Custom | |
| Commented-out code, unused names | Tool | Ruff `ERA001`, `F401`, `F841` |
| `noqa` on an unused import, also with a reason | Custom | Run `F401` with `--ignore-noqa` |
| Module name with a hyphen | Tool | Ruff `N999` |
| Blocking call in async code | Tool | Ruff `ASYNC210`, `ASYNC220`, `ASYNC230`, `ASYNC251` |
| Test that passes for the wrong reason | Tool | Ruff `B017`, `PT011`, `PT015`, `PT017` |
| Duplicate keys that disappear | Partial | Ruff `F601`, `B035` for literals, `B905` for `zip` |
| Re-export module kept only for old imports | Partial | Ruff `PLC0414` finds the alias form only |
| Function with too many responsibilities | Partial | Ruff `C901`, `PLR0912`, `PLR0913`, `PLR0915`. See [limits](#conflicts-found) |
| Business logic mixed with I/O | Partial | import-linter, after the project declares its layers |
| Copied helper logic | Partial | A duplicate finder |
| Configuration read outside the boundary, `rich` outside the terminal adapter | Partial | Ruff `TID251`, after the project declares its layers |
| `print()` in library code | Partial | Ruff `T201`, after the project lists its command-line files |
| Fixed paths | Partial | Ruff `S108` finds temporary paths only |
| Hardcoded secrets | Partial | gitleaks. Ruff `S105` and `S106` gave ten false alarms out of ten |
| `main() -> int`, `raise SystemExit(main())`, `__main__` guard | Custom | |
| Empty `requirements.txt`, vendored library, repeated `.venv` setup in wrappers | Custom | |
| Errors printed on standard output, script that works only from the root | CI | A test that runs the command and reads both streams |
| Exact pins, hashes, and an updated lockfile | CI | `pip install --require-hashes`, or the frozen check of the package manager |
| Tests that depend on order, or have no time limit | CI | pytest-randomly, pytest-timeout |
| Changed behavior without a test | CI | diff-cover, as a signal only |
| Mocked internals, hooks instead of collaborators, fuzzy parsing, changed input payloads, raw dumps, needless async, wrapper choice | Skill | |

## Bash

Source: `internal-bash`, `internal-bash-script`.

| Rule in the skills | Mark | Tool and rule |
| --- | --- | --- |
| Quote expansions | Tool | ShellCheck `SC2086` |
| `cd` without a failure exit | Tool | ShellCheck `SC2164` |
| `read` without `-r` | Tool | ShellCheck `SC2162` |
| `for f in $(ls)` | Tool | ShellCheck `SC2045` |
| Bash syntax under a POSIX shebang | Tool | ShellCheck `SC3xxx` |
| Backticks, `[ ]` in Bash | Tool | ShellCheck `SC2006`, and `SC2292`, optional |
| Variable in the `printf` format | Tool | ShellCheck `SC2059` |
| Indentation | Tool | shfmt, with `.editorconfig` |
| Final newline | Tool | Hook `end-of-file-fixer`, now commented out |
| Executable bit and shebang agree | Tool | Two hooks of `pre-commit-hooks` |
| Hidden failure in a condition or an assignment | Partial | ShellCheck `SC2155`, and `SC2310`, optional |
| `rm -rf` on a variable | Partial | ShellCheck `SC2115` finds one form. `--` needs a custom check |
| `set -euo pipefail` in executed Bash, `set -eu` in POSIX `sh` | Custom | ShellCheck does not find it |
| `eval`, `bash -c` with untrusted text, commands built as strings | Custom | A check can find the form. Trust in the text stays in the skill |
| Downloaded code that runs without verification, fixed temporary files | Custom | |
| Statements between functions | Custom | |
| Required commands not checked with `command -v`, unmatched glob | Partial | A test with a small `PATH` or an empty folder |
| Child command that consumes the input of the script | CI | A test with a stub that reads standard input |
| Bash 4 features on macOS | Custom | Or run the script with `/bin/bash` 3.2 |
| Sourced file that changes shell options | Custom | |
| Cleanup `trap`, blank line between functions, `main` entry, 300 and 400 lines | Custom | |
| Purpose and usage header, `--help` works | Custom, CI | |
| Secrets | Tool | gitleaks |
| Dialect choice, safe retries, dry run, clear messages | Skill | |

## Node.js And TypeScript

Source: `internal-nodejs`, `internal-nodejs-project`. The dashboard in
`cloud-strategy-finops` uses TypeScript 7. `typescript-eslint` 8.79.0 supports versions
below 6.1, so the trial uses Oxlint 1.100.0 with `oxlint-tsgolint`. It has the same rules,
with other prefixes.

| Rule in the skills | Mark | Tool and rule |
| --- | --- | --- |
| Promise that nobody handles | Tool | `no-floating-promises`, `no-misused-promises`, `prefer-promise-reject-errors` |
| `any` without a reason | Partial | The tool finds each `any`, not the reason: `no-explicit-any`, and `no-unsafe-*` where `any` spreads |
| `@ts-ignore` without a reason | Tool | `ban-ts-comment` |
| `eval()`, `new Function()` | Tool | `no-eval`, `no-new-func`, `no-implied-eval` |
| Swallowed or changed errors | Tool | `no-empty`, `no-useless-catch`, `only-throw-error`, `preserve-caught-error` |
| Strict types at the boundary | Tool | `strict` in `tsconfig.json`, and `tsc --noEmit` |
| Missing case in a `switch` | Tool | `switch-exhaustiveness-check` |
| Import cycle | Tool | `import/no-cycle` |
| Unused files, exports, dependencies | Tool | knip |
| Blocking I/O | Partial | `node/no-sync`, off for scripts and tests |
| Logs on the wrong stream | Partial | `no-console`, off for scripts |
| Configuration read outside the boundary | Partial | `node/no-process-env` |
| Request without a time limit | Partial | `no-restricted-globals` on `fetch`, so the code uses one client with a timeout |
| Await in a loop | Partial | `no-await-in-loop`. The order can be intended |
| Domain code that imports transport code | Partial | dependency-cruiser, after the project declares its layers |
| Module system mismatch | Partial | `tsc`, and a run of the built package |
| User input in `exec()` | Partial | eslint-plugin-security `detect-child-process`. Not tried in Oxlint |
| Secrets | Tool | gitleaks |
| Reproducible install | CI | `npm ci` |
| Stream errors, cleanup, input validation, framework migration, mocked internals | Skill | |

Oxlint 1.100.0 does not have `require-atomic-updates`.

## Bun

No skill mentions Bun. A Bun project uses the Node.js rules above, except `npm ci`. These
rules are new, and come from tests with Bun 1.5.0:

| Rule | Mark | Reason observed |
| --- | --- | --- |
| `bun.lock` must exist | Custom | `bun install --frozen-lockfile` passes when no lockfile exists. It fails when the lockfile is old |
| Run `tsc --noEmit` apart | CI | Bun runs a file that has a type error |
| Set `CI=true` for tests | CI | With it, `test.only` fails. Without it, the other tests are skipped and the run passes |
| Report skipped tests | CI | `test.skip` passes, also with `CI=true` |
| Do not replace `bun run test` with `bun test` | Skill | `bun test` uses its own runner. On the dashboard it ran 88 tests; Vitest ran 101 |
| Exact versions, frozen lockfile, minimum age of a release | Tool | `bunfig.toml`: `exact`, `frozenLockfile`, `minimumReleaseAge` |
| Known vulnerabilities | CI | `bun audit` |

## Terraform

Source: `internal-terraform`, `internal-tf`, `internal-terraform-import`, and the imported
`antonbabenko-terraform-skill`.

| Rule in the skills | Mark | Tool and rule |
| --- | --- | --- |
| Formatting | Tool | `terraform fmt` |
| Description on variables and outputs | Tool | TFLint `terraform_documented_variables`, `terraform_documented_outputs`, off by default |
| Explicit variable type | Tool | TFLint `terraform_typed_variables` |
| `snake_case` names, no `//` comments | Tool | TFLint `terraform_naming_convention`, `terraform_comment_syntax`, off by default |
| `var.name`, not `"${var.name}"` | Tool | TFLint `terraform_deprecated_interpolation` |
| Unused declarations and providers | Tool | TFLint `terraform_unused_declarations`, `terraform_unused_required_providers` |
| Terraform and provider versions | Tool | TFLint `terraform_required_version`, `terraform_required_providers` |
| Validation that ignores its variable, cycle in a `postcondition` | Tool | `terraform validate` |
| Broad `any`, `default = ""`, fixed IDs and ARNs, `/* */` | Custom | |
| Argument order, numbered and reserved files | Custom | See [conflicts](#conflicts-found) |
| `ignore_changes = all`, `nonsensitive()` | Custom | |
| Network open to everyone, weak encryption | CI | trivy or checkov. Not tried |
| Lockfile for every platform | CI | Hook `terraform_providers_lock`, now commented out |
| Whole provider object in an output, object compared with a map | Custom | |
| Changed input or output names of a module | Custom | Compare the names with the base branch |
| Approved plan actions | CI | Policy on the plan JSON |
| Import safety: matching identity and state, no `-lock=false` or `state rm`, apply of the saved plan | Partial | The plan JSON is not enough. The import runner must check them |
| Useful validation, `count` or `for_each`, needless `local`, conversions, data source placement | Skill | |

Keep TFLint `terraform_standard_module_structure` off for roots. It asks for `main.tf` and
`variables.tf`, but our standard uses numbered files.

## Java And Spring

Source: `internal-java`, `internal-java-project`, `internal-java-spring-boot-development`.
No repository in the trial has Java, so these rules are not proven.

| Rule in the skills | Mark | Tool and rule |
| --- | --- | --- |
| Raw types and unchecked casts | Tool | `javac -Xlint:rawtypes,unchecked -Werror` |
| Swallowed or generic exceptions, lost cause | Tool | PMD `EmptyCatchBlock`, `AvoidCatchingGenericException`, `PreserveStackTrace` |
| Resource leaks | Tool | PMD `CloseResource` |
| Unused code | Tool | PMD `UnusedPrivateMethod`, `UnusedPrivateField`, `UnusedLocalVariable` |
| `System.out` in library code | Tool | ArchUnit `NO_CLASSES_SHOULD_ACCESS_STANDARD_STREAMS`, or PMD `SystemPrintln` |
| Field injection | Tool | ArchUnit `NO_CLASSES_SHOULD_USE_FIELD_INJECTION` |
| Untrusted deserialization, SQL concatenation | Partial | Find Security Bugs |
| Shared mutable state | Partial | SpotBugs `IS2_INCONSISTENT_SYNC`, `EI_EXPOSE_REP` |
| Domain that depends on I/O, cycles, entities in HTTP payloads | Partial | ArchUnit, after the project declares its layers |
| Scattered `@Value`, missing `@Valid` | Custom | ArchUnit rule of our own |
| Broad `@Transactional` on a class, transaction called from the same class | Partial | A rule finds the form. The skill decides if the scope is right |
| Startup failure that stays hidden | CI | A test that starts without the required configuration |
| `@SuppressWarnings` without a reason | Custom | |
| All tasks pass, with the wrapper if the project has one | CI | `./mvnw verify` or `./gradlew check` |
| Secrets | Tool | gitleaks |
| Inheritance, API design, concurrency model, test level | Skill | |

## Go

Source: `internal-go`, and the imported `antigravity-golang-pro`, which lists topics and
almost no rules. No repository in the trial has Go, so these rules are not proven.

| Rule in the skills | Mark | Tool and rule |
| --- | --- | --- |
| `gofmt`, `goimports` | Tool | golangci-lint formatters |
| Wrap errors with `%w` | Partial | golangci-lint `errorlint` |
| Ignored errors | Tool | golangci-lint `errcheck` |
| `go mod tidy` when metadata changes | CI | Compare the result with the commit |
| Tests | CI | `go test ./...` |
| Changed package name | Custom | Compare with the base branch |
| Interfaces, goroutine ownership, context | Skill | |

## Trial Results

Measured on 2026-12-31. The user asked for a dedicated branch in the other repositories.
Both branches are named `anti-slop-checks`, in a separate worktree. They have
configuration and development
dependencies only: no code change, no commit, no push.

| Repository | Branch starts from | Checks |
| --- | --- | --- |
| `cloud-strategy-finops` | `TCE-938-copilot-report-utilizzo-aziendale`, because `main` does not have the dashboard | Python, Bash, TypeScript, Bun |
| `eng-aws-authorization-v2` | `main` | Terraform, and also Python and Bash |
| This repository | No branch. Read only, because other sessions have changes here | Python, Bash |

Existing errors with the proposed rules:

| Check | This repository | finops | eng-aws |
| --- | --- | --- | --- |
| Ruff | 240 | 261 | 71 |
| Ruff, type hints only | 224 | 170 | 12 |
| ShellCheck, required rules | 0 | 0 | 3, only with local version 0.12.0 |
| ShellCheck `SC2292`, `[[ ]]` | 10 | 0 | 62 |
| shfmt, files to format | 3 of 4, with other options | 3 of 3 | 28 of 34 |
| TFLint | Not run | No Terraform | 4 |
| Oxlint | Not run | 33 | No TypeScript |

What the trial showed:

- **Pre-commit skips most of finops.** It ignores all Python in `azure/`, all Bash
  scripts, and all TypeScript. Of the 261 Ruff errors, 250 are in `azure/`. The trial
  branch adds these paths.
- **`--severity=warning` hides nothing today.** Without it, the required ShellCheck rules
  report no more errors in the three repositories.
- **`tsc` does not read `scripts/` in the dashboard.** The folder is not in
  `tsconfig.json`. Oxlint found the types that are not resolved there.
- **One dashboard test already fails.** `months.test.ts` fails on the same commit without
  our configuration.
- **Too many alarms.** `TID251` on `os.environ` gave most of its 210 results in `eng-aws`
  on GitHub Action inputs. `T201` gave 169 on command-line files. Both need the layers or
  the file list of each project, so they are not in the first set.

## What Does Not Move

- How to choose tests, boundaries, and the dialect.
- Safe changes: plan, confirmation, dry run, and the final report.
- Trust in the data, and failure policies.
- Rules about how the agent works and reports.

## Conflicts Found

- **Marking old errors.** PY-N04 forbids `noqa` without a reason. A ratchet that adds
  `noqa` to each old error breaks that rule. Use a baseline list outside the code, or
  write a reason on each mark. Decide this with D7.
- **Checkers inside skills.** `internal-bash`, `internal-json`, `internal-makefile`,
  `internal-markdown`, and `internal-yaml` contain their own checker. Some also contain
  their own rules. With D19, these rules move to the repository configuration.
- **Shared pre-commit file.** `local-sync-repos` copies one identical file and does not
  copy `pyproject.toml` or `.tflint.hcl`. The rules would not reach the other
  repositories. The sync also overwrites the CI workflow, so hooks and jobs of one
  repository would be lost. See the [conflict](setup-skill.md#conflicts-to-resolve).

- **Order of the arguments in a Terraform variable.** `internal-tf` asks for `type`, then
  `description`. The imported Terraform skill asks for the opposite. In `eng-aws`, 59
  variables follow the first order and 29 the second.
- **Limits on size and complexity.** The skills ask to report complexity only with
  evidence. A fixed limit blocks code that nobody proved wrong. With the default limits,
  Ruff reports 59 errors here, 51 in finops, and 138 in `eng-aws`.
- **Coverage threshold.** The skills say that line coverage is not the goal. Use it as a
  signal, not as a gate.

## Evidence

Read on 2026-12-31. The main agent read the internal skills of each language with their
references. It only searched, and did not fully read, `internal-terraform-import`, the
Bash references about tests, output, and templates, and the imported Go and Terraform
skills. Ruff rules were looked up in version 0.15.11. Other rule names were found in the
official source. ShellCheck, TFLint, Oxlint, and Bun were run. PMD, SpotBugs, ArchUnit,
golangci-lint, pyright, and the CI tools were not run. The hooks were run with pre-commit on
temporary copies of the two branches. gpt-6.3-astra
compared the tables with the skills. The main agent checked its findings in the files and
added them.
