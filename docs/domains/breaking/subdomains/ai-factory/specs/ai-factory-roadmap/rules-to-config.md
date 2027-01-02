---
status: accepted
---

# Rules To Move Into Configuration

This inventory lists the rules that the [creator](creator-plan.md) installs, and the rules in the
language skills whose measurable part can move into configuration. No skill has changed. The
[roadmap](spec.md#decisions) owns the decisions. D19 says where the rules live, and D16 says when a
rule can leave a skill.

**Updated on 2027-01-02.** The user accepted all the selections below, also Dockerfile, Java and
Spring, Go, and the full Python and Bash list. Java and Go are configuration only: nobody has proven
them on real code of ours.

This repository is public, and the rules were tried on private repositories too. This document
keeps the general lessons and no name, path, or defect of a private repository. It uses two neutral
names:

| Name | What it contains |
| --- | --- |
| Repository A | A Node.js and TypeScript dashboard, with Python and Bash |
| Repository B | Terraform, composite actions, Python, and Bash |

Do not add private names, paths, or findings here. The
[private notes](creator-plan.md#where-the-material-is) have them.

## Where Each Part Lives

Accepted by the user with D19:

| Part | Does | Does not |
| --- | --- | --- |
| Native configuration in each repository, such as `pyproject.toml`, `.shellcheckrc`, and `.tflint.hcl` | Holds the rules. The editor, pre-commit, and CI read the same file | Depend on a skill |
| Pre-commit | Runs the fast checks on files, with pinned tool versions | Contain rules in its arguments, run slow tests, or replace CI. A person can skip it with `--no-verify` |
| CI | Runs the same [groups](creator-plan.md#one-workflow-per-repository) as the verify command, one job for each group, at the same time: hooks, types, policies, tests, and builds, with the dependencies of the project. The gate turns red on every error. GitHub does not require it for the merge for now (D4) | Use a second set of rules |
| [Setup skill](setup-skill.md) | Holds the templates and the script that installs and proves them | Run the daily checks |
| Language skills | Keep the judgment | Hold rules, checkers, or tool configuration |

If the rules stay inside a skill, they run only when an agent loads that skill. A person
and CI do not get them. Two copies also drift: `internal-markdown` enables 5 Markdown
rules, and the root configuration enables almost all of them.

Two runners with different rules cause the same problem. Today pre-commit sets
`--severity=warning` for ShellCheck and skips the skills. `validate-code.sh` checks the
skills at the default severity. Ruff also has rules in the hook arguments. The new setup does not
align these old paths: it stands alone, and the user removes the old parts later (R16).

## Verification Workflow

One rule has one home, and three moments run it:

| Moment | What runs | Blocks |
| --- | --- | --- |
| Commit | Fast checks on the changed files: `pre-commit` | The commit, if the person installed the hook |
| Before "done" | The complete check: `./verify-ai-factory.sh` | Nothing by itself |
| Pull request | The same checks, one job for each group: `ai-factory.yml` | The check turns red. GitHub does not require it for now (D4) |

The [creator plan](creator-plan.md#local-verification) owns the command and the workflow. The
old `./validate-code.sh`, `_code-analysis.yml`, and `_pre-commit.yml` stay separate (R16).

The rules live in `pyproject.toml`, `pytest.ini`, and the equivalent file of each tool. The
three moments only run the tools.

A rule enters only after these steps:

1. Find an existing tool that has the rule.
2. Run it on one valid case and one wrong case.
3. Run it on real code, and open the findings: real defects or noise.
4. Compare the files that it read with `git ls-files`.
5. Then choose: block, report only, or reject. If no tool passes step 1, the rule is a
   candidate for the product.

Java and Go did not complete steps 3 and 4. The setup marks them "not proven" (R17).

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
| Lost cause when an error is raised again | Skill | Ruff `B904` exists, but the selection rejects it |
| `os.system()`, `shell=True` | Tool | Ruff `S602`, `S604`, `S605` |
| `subprocess.run` without a check of the result | Tool | Ruff `PLW1510` |
| `eval()`, `exec()`, `pickle` | Partial | Ruff `S307`, `S301`. Nothing blocks `exec()`: the selection rejects `S102` |
| Request without a timeout | Partial | Ruff `S113`. It does not see `urllib`: an ast-grep rule is [accepted](#python-and-bash-rules) |
| Type hints on public signatures | Partial | Pyright finds wrong types. The selection rejects Ruff `ANN*`, so a missing hint passes |
| Suppression without a code, or without use | Tool | Ruff `PGH003`, `PGH004`, `RUF100` |
| Suppression without a written reason | Custom | |
| Commented-out code, unused names | Partial | Ruff `F401`, `F841`. The selection rejects `ERA001`, so commented-out code passes |
| `noqa` on an unused import, also with a reason | Tool | Run Ruff `F401` with `--ignore-noqa` |
| Module name with a hyphen | Tool | Ruff `N999` |
| Blocking call in async code | Partial | Ruff `ASYNC*`, report only: all these rules also find correct code |
| Test that passes for the wrong reason | Partial | Ruff `B017`. `PT011` only reports. `PGH005`, `PT010`, and `PT025` are [accepted](#python-and-bash-rules) |
| Duplicate keys that disappear | Partial | Ruff `F601`. `B035` is [accepted](#python-and-bash-rules) |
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
| Tests that depend on order, or have no time limit | CI | pytest-randomly. The time limit of the CI job (D38) stops a test that hangs |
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
| Bash syntax under a POSIX shebang | Tool | ShellCheck `SC3xxx`. Not active here: the runner forces `-s bash` |
| Backticks, `[ ]` in Bash | Partial | ShellCheck `SC2006`. `SC2292` is rejected |
| Variable in the `printf` format | Tool | ShellCheck `SC2059` |
| Indentation | Tool | shfmt, with `.editorconfig` |
| Final newline | Tool | Hook `end-of-file-fixer`, now commented out |
| Executable bit and shebang agree | Tool | Two hooks of `pre-commit-hooks`. Only one is on; the other gives mostly noise |
| Hidden failure in a condition or an assignment | Partial | ShellCheck `SC2155`, and `SC2310`, optional |
| `rm -rf` on a variable | Partial | ShellCheck `SC2115` finds one form. `--` needs a custom check |
| `set -euo pipefail` in executed Bash, `set -eu` in POSIX `sh` | Custom | ShellCheck does not find it |
| `eval`, `bash -c` with untrusted text, commands built as strings | Partial | An ast-grep report rule for `eval` is [accepted](#python-and-bash-rules). Trust in the text stays in the skill |
| Downloaded code that runs without verification, fixed temporary files | Partial | An ast-grep rule for `curl ... \| sh` is [accepted](#python-and-bash-rules). A saved file needs a person |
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

Source: `internal-nodejs`, `internal-nodejs-project`. The trial code uses
TypeScript 7. `typescript-eslint` 8.79.0 supports versions below 6.1, so the trial uses Oxlint
1.100.0 with `oxlint-tsgolint`. It has the same rules, with other prefixes.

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
| User input in `exec()` | Partial | `no-restricted-imports` on `node:child_process`, so the code uses one wrapper. `detect-child-process` missed `spawn` with `shell: true` |
| Secrets | Tool | gitleaks |
| Reproducible install | CI | `npm ci` |
| Stream errors, cleanup, input validation, framework migration, mocked internals | Skill | |

Oxlint 1.100.0 does not have `require-atomic-updates`.

## Bun

Deferred (R7): the first version has no Bun recipe, because we found no Bun project.

No skill mentions Bun. A Bun project uses the Node.js rules above, except `npm ci`. These
rules are new, and come from tests with Bun 1.5.0:

| Rule | Mark | Reason observed |
| --- | --- | --- |
| `bun.lock` must exist | Custom | `bun install --frozen-lockfile` passes when no lockfile exists. It fails when the lockfile is old |
| Run `tsc --noEmit` apart | CI | Bun runs a file that has a type error |
| Set `CI=true` for tests | CI | With it, `test.only` fails. Without it, the other tests are skipped and the run passes |
| No focused or skipped tests | Tool | `no-restricted-properties` on `test`, `it`, and `describe`. `test.skip` passes also with `CI=true`. The `jest/` and `vitest/` rules of Oxlint report nothing on `bun:test` |
| Do not replace `bun run test` with `bun test` | Skill | `bun test` uses its own runner, and it ran fewer tests than Vitest on the same project |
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
| Network open to everyone, weak encryption | CI | Checkov, [19 rules](#terraform-rules) |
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
The accepted selection is in
[Java And Spring Rules](#java-and-spring-rules). It is configuration only, not proven (R17).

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
almost no rules. The accepted selection is in [Go Rules](#go-rules). It is configuration only, not
proven (R17).

| Rule in the skills | Mark | Tool and rule |
| --- | --- | --- |
| `gofmt`, `goimports` | Tool | golangci-lint formatters |
| Wrap errors with `%w` | Partial | golangci-lint `errorlint` |
| Ignored errors | Tool | golangci-lint `errcheck` |
| `go mod tidy` when metadata changes | CI | Compare the result with the commit |
| Tests | CI | `go test ./...` |
| Changed package name | Custom | Compare with the base branch |
| Interfaces, goroutine ownership, context | Skill | |

## Code Organized In Contexts

The first inventory had only one "Partial" row for this in most languages, and the trial
branches had no such rule. The skills also say little: only `internal-java-project` asks
for explicit boundaries. The
[AI factory source](../../sources/2026-12-31-ai-dlc-space-manual-start.md), section 4.3,
puts these rules first, before tests and instructions.

Each project must declare its contexts. No tool can guess them. Then four rules apply:

1. A file that belongs to no context fails.
2. A context uses another one only in the allowed direction.
3. A context uses only the public entry of another one.
4. The domain does no input or output.

| Language | Tool | Limit |
| --- | --- | --- |
| Python | import-linter: `layers`, `forbidden`, `independence`, `protected`, `exhaustive` | It reads real packages only. It does not see links made with `sys.path` |
| Node.js, TypeScript, Bun | dependency-cruiser | TypeScript 7.0.2 gave a false pass. Version 7.1.2 works |
| Java | ArchUnit with `ensureAllClassesAreContainedInArchitecture`. Spring Modulith for Spring Boot | Not proven on our code |
| Go | `internal/` folders and the compiler first, then go-arch-lint | Not proven on our code |
| Terraform | No boundary tool found | Module paths and state links need a custom rule |
| Bash | No boundary tool found | `source` paths need a custom rule |

What the trials showed:

- dependency-cruiser found production code that imported a type from test data. It also blocked a
  forbidden import and a new folder without a context. A valid import passed.
- import-linter blocked a forbidden import between real packages. It passed with 0 links read when
  the code used `sys.path` to find the shared modules. That code must become a real package first.
- A new package passes without an error, unless the `layers` contract has `exhaustive = True`.

A context described only in prose cannot be read by a tool. The user accepted D23: declare the
contexts in the configuration of the tool of each language, without a new format, and start with one
allowed and one forbidden dependency. The setup proposes a boundary only when a person names it.

## Proof That The Code Works

These rules belong to CI, after the static checks (D18). They come from the clean research
agent and from the AI factory source, sections 5 to 5.3. They were not run, except the
ast-grep rules.

| Rule | Python | Node.js, TypeScript, Bun | Java | Go | Terraform | Bash |
| --- | --- | --- | --- | --- | --- | --- |
| Test without an assertion | ast-grep | Vitest `expect.requireAssertions`. Bun: lint rule, to prove | PMD `UnitTestShouldIncludeAssert` | ast-grep | ast-grep | Open |
| Focused, skipped, or not executed test | pytest `strict`, visible skips | Vitest `allowOnly: false`, Node `--test-forbid-only`, Bun with `CI` set | Error Prone `JUnit4TestNotRun` | `forbidigo` for skips | Custom | Open |
| Tests that depend on order | pytest-randomly | Vitest `--sequence.shuffle`, Bun `--randomize` | JUnit random order | `-shuffle=on` | None found | None found |
| Tests that do not notice a broken line | cosmic-ray on changed code | StrykerJS with `thresholds.break` | PIT | gremlins with `--fail-on` | None found | None found |
| Changed lines without a test | diff-cover | diff-cover | diff-cover | diff-cover, after a conversion | None found | None found |

- Mutation testing and diff-cover report at first. They do not block.
- A test without an assertion asks for a review. Some of these tests are valid: they prove that a
  valid input raises no error.
- StrykerJS has no limit by default, and gremlins can pass when it proves nothing. Set the
  limit.
- `terraform test` uses `apply` by default. The verifier never runs it.
- The research recommends Bats for Bash. D13 rejects it: test Bash commands with Python tests.

## Existing Violations

**Updated on 2027-01-02.** The first version does not use this comparison (R3, R10). The verifier and
CI fail on every blocking finding, also an old one. The text below stays as evidence, if the user
asks for the comparison later.

The user accepted D7 on 2026-12-31. The first proposal counted the errors for each file and rule.
It was wrong: the AI factory source, section 5.3, asks to compare each occurrence. In a
test, one fixed error and one new error kept the total at 261, so a count saw no
problem.

The decision is to compare the change with the base branch. Run the same check, with the
same version and rules, on both. Follow each line with git. An error is old only if it was
already on the same line. No list of old errors is necessary, and no `noqa` is added.

| Case tried with a prototype | Result |
| --- | --- |
| Lines only move down | No new error |
| An old error is fixed | No new error |
| A file is renamed | No new error |
| A file is renamed and gets one more error | 1 new error |
| The same wrong text moves to another function | 1 new error. The first prototype missed it |
| An import becomes unused, but its line does not change | 1 new error. A filter on changed lines misses it |
| An old wrong line is edited but stays wrong | 1 new error. This is a limit: who edits the line must fix it |

If one of the two checks does not finish, the comparison fails. dependency-cruiser has its
own list of known errors, by occurrence, and jscpd compares with a git reference. Use these
functions where they exist. No equal function was found in Ruff, ShellCheck, TFLint, or
Oxlint.

Two existing tools were tried on 2026-12-31, before more work on the prototype. Neither one
replaces it:

| Tool | Correct | Wrong |
| --- | --- | --- |
| reviewdog 0.21.3, with TFLint and yamllint | Moved lines, new error on a new line | It misses a variable that loses its last user, because the line of the variable does not change |
| SARIF Multitool 5.10.0, with TFLint and Ruff | 5 of the 7 cases above, and 6 of 6 with TFLint | It misses the wrong text that moves to another function. On a renamed file with one more error, it reports 2 new errors |

SARIF Multitool also always exits with 0, and yamllint, ShellCheck, and actionlint do not write
SARIF without another tool. The comparison stays a piece of our product.

The prototype now reads Ruff, TFLint, yamllint, and zizmor. All its cases pass on macOS. It did not run
on Linux, in CI, or as a hook, and the corrected version has not had a second challenge. The commits to
compare are:

| Where | Base | Head |
| --- | --- | --- |
| Local | The only common ancestor with the base branch | The files on disk |
| Pull request | `HEAD^1` of the merge commit that CI tests. `HEAD^2` must be the head of the pull request | The merge commit |
| Push | `before` | The pushed commit |

Do not use `base.sha` on a pull request: in some real runs it was older than the real base.
If the base is missing, the check fails.

## Our Own Tool

**Updated on 2027-01-02.** The first version has two always-active checks of our own: an executable
script without a `set` line, and a suppression without a reason. The check that each tool read every
file runs only in `prove` (R12). The comparison is out (R3).

The user revised D22 on 2026-12-31. We build one Python product, only for checks that existing
tools cannot do. It does not reinvent a rule that a tool already has. The
[first selection](#rules-selected-from-the-internet) gives the checks that remain for Python
and Bash. These are the pieces known before that selection:

| Missing piece | Answer | State |
| --- | --- | --- |
| Patterns that no linter has, such as a test without an assertion, a suppression without a reason, `type = any`, or a script without `set -euo pipefail` | Our rules for ast-grep, in the repository. Each rule has a valid and a wrong example, and ast-grep tests them | 7 rules ran on Python, Bash, and Terraform. The examples found an error in one rule |
| Old and new errors | One small script, the [comparison](#existing-violations) | Prototype |
| A check that passes but reads nothing | One small script that runs the real configuration on one allowed and one forbidden case, and verifies that some known real files were read | Not written |
| Links that no tool sees, such as `sys.path` | First make the shared code a real Python package, then import-linter reads it. Write a check only for a problem that remains | Not tried |
| Tests weakened in a change | Try testwitness or honest-ci. They ask for a review | Not tried |

Reasons:

- Two checks passed without reading the code on the same day: dependency-cruiser with 0
  modules, and import-linter with 0 dependencies. To count the files is not enough: 1 file
  of 42 is also a false pass.
- A checker of ours can also be wrong. The prototype for contexts did not see folders
  without `__init__.py`.
- A repository with thousands of lines of its own checks already exists. A universal tool adds
  maintenance.

The research agent said not to build a tool now, and gpt-6.3-astra prefers separate pieces.
The user chose one product with a strict entry rule. If few checks remain when the catalog is
complete, D22 keeps the small scripts instead.

The prototypes are in [prototypes](prototypes/). They are evidence, not final code:

| Prototype | Run it from the `prototypes` folder |
| --- | --- |
| `ast-grep/`, the 7 rules with their examples | `cd ast-grep && ast-grep test --skip-snapshot-tests`. To scan a repository, add `--no-ignore hidden` |
| `compare_findings.py`, the comparison for Ruff, TFLint, yamllint, and zizmor | `python3 compare_findings_cases.py`, with the four tools in the path. The cases for each known limit say so |
| `action_links.py`, links made with `sys.path` | Run it from the root of a repository with Python composite actions |

## Rules Selected From The Internet

Checked on 2026-12-31 with claude-opus-5.6, for this repository first: 168 Python files and 12
Bash scripts of our own. Style rules, duplicates, and rules with
only false alarms are out. The full official lists that D26 requires are in
[Python And Bash Rules](#python-and-bash-rules).

**Main result:** the first gain is coverage, not more rules.

**State:** the user accepted the selection on 2026-12-31. [Applied Here](#applied-here) shows
the current state. These were the gaps before the change:

| Gap in this repository | Evidence |
| --- | --- |
| Ruff skips 32 Python files of our skills, 16,451 lines | `_python_lint` in `tools/validate_code/validate_code.py` reads only the `tests` folder of each skill. The pre-commit filter reads 69 of 168 files |
| The ShellCheck hook reads 1 of 12 scripts | Its `files` filter. `--severity=warning` also hides `SC2086` and `SC2162` |
| The ShellCheck version in the hook misses `SC2337` | The hook has 0.11.0.1. Version 0.12.0.1 has the rule |

### Applied Here

Applied on 2026-12-31. `./validate-code.sh` passes.

| Part | Result |
| --- | --- |
| Ruff in `./validate-code.sh` | Reads 171 of 171 own Python files. The rules are in `pyproject.toml`. All findings are corrected |
| pytest | The four strict options are in `pytest.ini`. A wrong case for three of them fails |
| ShellCheck in `./validate-code.sh` | It read the 12 `.sh` files at full severity. No change. It misses 4 Git hooks without an extension in `.github/hooks` |
| `RUF100` | Waits. The shared pre-commit hook ignores `E402`, so valid comments look unused |
| `.pre-commit-config.yaml` | It has the hook `static-checks` (D33), in commit `6b98ad6`. Since D40, `local-sync-repos` no longer copies it to other repositories |

A newer ShellCheck and full severity find old errors in other repositories. Plan their correction
before the installation there.

### Block

| Language | Rules | Findings here |
| --- | --- | --- |
| Python, silent failures | `E722`, `S110`, `S112`, `PLW1510` | 15 `PLW1510`. The 11 opened already handle the result: add `check=False` |
| Python, unsafe calls | `S602`, `S604`, `S605`, `S307`, `S301`, `S113`, `S506` | 0 |
| Python, code or test without effect | `B015`, `B017`, `B018`, `PLW0133` | 0 |
| Python, shared state and lost exception | `B006`, `B012` | 0 |
| Python, suppressions | `PGH003`, `PGH004`, `RUF100`, `RUF102`, `RUF103` | 3 `RUF100`, all real |
| pytest | `strict_config`, `strict_markers`, `strict_xfail`, `empty_parameter_set_mark = fail_at_collect` | 0. Do not use `strict = true`: it breaks the collection of `test_skill_eval.py` |
| Bash | All ShellCheck default rules at full severity, version 0.12, with `SC2337` | 0 |

With the current Ruff rules added, the total was 19 findings in 168 files.

### Report Only

| Language | Rules | Reason |
| --- | --- | --- |
| Python | `BLE001` | 5 findings, all correct error boundaries. D7 does not allow `noqa` |
| Python | `PT011` | 13 findings, 1 real: `test_candidate.py:2196` in `local-agent-sync-external-resources` |
| Python | vulture at 60% confidence | 17 names without a reference in the code |
| Python | mypy with `warn_unused_ignores` | 28 useless `type: ignore`. The 14 type errors opened were not defects |
| Bash | `SC2310`, `SC2311`, `SC2312` | Many false alarms, but they found the most serious defects |

### Rejected

- Python: `B904`, `B023`, `S102`, `S202`, `PT012`, `PT015`, `PT017`, `B905`, `ERA001`, `ANN*`,
  `S603`, `S607`, `TRY003`, `PLR2004`, deptry. Here they gave noise, style, or no defect. This
  corrects some `Tool` rows of the [Python table](#python).
- Bash: `enable=all`, `SC2250`, `SC2292`, `SC2249`, a mandatory `set -euo pipefail` text, a
  linter for Bash 3.2, a migration to Bats. For Bash 3.2, run the existing tests with the
  macOS `/bin/bash`.
- Test without an assertion: 8 of 966 test functions, all valid. The prototype rule is wrong here.

### Node.js, TypeScript, And Bun

Selected on 2026-12-31 in a trial branch of repository A. The user accepted it on the same day (D32).
The [limits](#applied-in-repository-a) come from that trial. No repository has Bun code, so the Bun
rules ran only on small examples.

**Main result:** coverage comes first here too. Before the change, Oxlint and `tsc` skipped some of
the own files, and no workflow ran npm, `tsc`, or the tests.

| Rule to block | Applies to | Defect that it stops |
| --- | --- | --- |
| Every own file is in Oxlint and in a `tsconfig.json` | Both | Code that nobody checks |
| `unicorn/no-abusive-eslint-disable` | Both | One comment that disables all rules |
| `typescript/return-await` with `in-try-catch` | Both | An error that escapes from `catch` |
| `no-restricted-imports` on `child_process`, off in tests | Both | A process without a time limit, or with shell input |
| `no-empty-function`, off in tests | Both | `.catch(() => {})` |
| `noFallthroughCasesInSwitch` | Both | The wrong branch runs |
| `expect.requireAssertions` | Vitest | A test without an assertion |
| `min-release-age` and `strict-allow-scripts` | npm | A new malicious package |
| `no-restricted-properties` on `.only` and `.skip` | Bun | Tests that silently do not run |

- Report only: `no-unsafe-type-assertion`, knip, and random test order.
- Rejected: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`,
  `noPropertyAccessFromIndexSignature`, `no-non-null-assertion`,
  `no-unnecessary-condition`, `strict-boolean-expressions`, `require-await`,
  `no-conditional-expect`, `strict-void-return`, and Biome.
- Not verified: `bun audit`, random order in Bun, StrykerJS, and any rule on real Bun code.

#### Applied In Repository A

Applied on 2026-12-31 as configuration only. The Oxlint, `tsc`, Vitest, and npm rules failed on a
wrong case. They passed on a valid case, except where the limits below say otherwise.

- **The type check reads the tests and the scripts too.** A build that starts with `tsc` stops until
  the old type errors in the tests are corrected.
- **The Oxlint configuration is in the root.** Oxlint rejects paths that contain `..`, so it cannot
  read the other files from a subfolder.
- **A root `tsconfig.json` is necessary** when the project is in a subfolder. Without it, files
  outside the project give many false findings, because the types do not resolve. The root file has
  `files: []` and references only.
- **Two exceptions, accepted by the user:** `typescript/no-unsafe-*` is off in JavaScript files,
  which have no types, and `test()` of `node:test` can stay without `await`.

Limits that the trial found:

- **Old npm ignores both settings, without a failure.** In the versions tried, `min-release-age`
  works from npm 11.10.0 and `strict-allow-scripts` from 11.16.0. The user chose to require the
  latest LTS: Node.js `^26.15.1` and npm `>=11.21.3`, in `engines` with `engine-strict=true`.
- **`npm ci` does not check `min-release-age`.** It installs a new version that is already in the
  lockfile. The setting protects only the moment when a person adds or updates a package.
- **An install script is approved for one package version.** Each update needs a new approval. Each
  repository owns its list: the setup proposes it and copies none.
- **`no-restricted-imports` does not see `require('child_process')`,** or an import with a
  computed name. The rule is also off in tests.
- **`return-await` with `in-try-catch` also reports a harmless `return await`** outside `try`. The
  option `error-handling-correctness-only` found the real defect without this false alarm.
- **`expect.requireAssertions` needs only one assertion.** It does not see a second one that is
  skipped.
- **The hooks must cover the same files as the tools.** Before the change, a change to one file
  outside the project folder skipped Oxlint.

#### GitHub Actions Rules

Accepted on 2026-12-31 (D38) and [applied in the trial branches](#applied-in-the-trial-branches).
Measured on about 200 workflows, with actionlint 1.7.12, zizmor 1.30.1, and check-jsonschema 0.40.0.
`gpt-6.3-astra` challenged the selection, and the corrections are included. Each rule was tried on a
wrong and a valid case.

| Rule to block | Defect that it stops |
| --- | --- |
| actionlint, default rules | Broken workflow, wrong input, bad shell |
| zizmor with `--min-confidence medium --strict-collection`, without `self-repository` | Input text that runs as code, token with too many permissions, action without a fixed version |
| check-jsonschema, `custom.github-workflows-require-timeout` | A job that can run for 6 hours |

- **Report only:** the zizmor findings with low confidence: `artipacked`, `github-env`,
  and part of `template-injection`. The confidence filter hides them, so the report needs a second run
  without the filter.
- **Rejected for now:** `self-repository`. GitHub recommends `$/` for actions of the same
  repository since 2026-07-30, but actionlint 1.7.12 rejects that form. Try again with the next
  actionlint release.
- **Rejected:** `anonymous-definition` and the `vendor.*` schemas, which add no useful defect.
- **`--strict-collection` is necessary.** Without it, zizmor skips an invalid workflow and passes
  if another file is valid.
- **`dangerous-triggers` needs an inline ignore with a reason.** zizmor accepts an ignore without
  a reason, so the product check on suppressions must cover it.
- **Not tried:** the zizmor audits that need the network. They belong in CI.

#### Terraform Rules

Accepted on 2026-12-31 (D39) and [applied in the trial branches](#applied-in-the-trial-branches).
Measured on about 150 folders, with TFLint 0.66.0 and Checkov 3.4.20.

| Rule to block | Defect that it stops |
| --- | --- |
| `terraform fmt -check` and `terraform validate` | Format and broken code. `validate` needs `init -backend=false`, without cloud credentials |
| TFLint preset `all`, without `terraform_standard_module_structure` | Missing type, description, or version; unused code |
| TFLint plugin of each cloud that the repository uses, without credentials | Values that the cloud rejects, retired runtimes |
| 19 Checkov rules, listed below | Network open to everyone, public storage, missing encryption or logs |

The 19 Checkov rules are `CKV_AWS_16`, `17`, `20`, `24`, `25`, `36`, `53`, `54`, `55`, `56`, `57`,
`277`, `CKV2_AWS_6`, `CKV_AZURE_10`, `44`, `190`, `CKV2_AZURE_47`, and `CKV_GCP_2`, `28`.

- **Report only:** all other Checkov rules. Most are preferences, such as customer keys or one year of logs.
- **`CKV_AWS_110`, privilege escalation, stays in the report.** It finds
  `iam:CreatePolicyVersion`, but it does not see `iam:PutRolePolicy` with
  `iam:AttachRolePolicy`.
- **Checkov can give a false pass.** If the only file does not parse, it exits 0. With
  `CKV_PARSE_ERROR_FAIL=true` it exits 1. The setup must always set this variable.
- **Checkov can compare with the base branch.** The first version does not use it (R3). Its baseline
  ignored an old finding on moved
  lines and failed on a new one. It compares the resource and the rule, not the line.
- **One repository can use two clouds.** Install every plugin that applies.
- **Checkov, not Trivy.** Checkov has the baseline and an exception with a reason. Trivy had
  compromised releases in March 2026. We did not compare the two on our code.
- **Not worth a check of our own:** `type = any`, `default = ""`, `ignore_changes = all`, and
  `nonsensitive()`. They are rare in our code.

#### Markdown, JSON, And YAML Rules

Accepted on 2026-12-31 (D42) and [applied in both trial branches](#applied-in-the-trial-branches).
Measured on more than 1,000 files for each language. The tools were pre-commit-hooks 6.0.0, yamllint
1.38.0, markdownlint-cli2 0.25.0, lychee 0.25.0, and
check-jsonschema 0.40.0. `gpt-6.3-astra` challenged the selection, and the corrections are
included.

| Language | Rule to block | Defect that it stops |
| --- | --- | --- |
| Markdown | `MD056` | A table row with too many or too few cells. The extra text disappears |
| Markdown | lychee, local files and headings only | A link to a missing file or heading |
| JSON | `check-json` | Broken syntax and duplicate keys |
| JSON and YAML | check-jsonschema, only where the repository has its own schema, and `vendor.dependabot` | A wrong or missing field |
| YAML | `check-yaml -m` | Broken syntax, duplicate keys, unknown tags |
| YAML | yamllint, only the 5 rules below | A value that changes meaning without an error, such as an ID with an initial zero and without quotes |

Exclude the files that are wrong on purpose, such as test fixtures, and the templates of other tools.
The yamllint rules are:

```yaml
rules:
  key-duplicates: {forbid-duplicated-merge-keys: true}
  octal-values: {forbid-implicit-octal: true, forbid-explicit-octal: true}
  quoted-strings: {check-keys: true, required: false, extra-required: ['^0[0-9]+$']}
  anchors: {forbid-undeclared-aliases: true, forbid-duplicated-anchors: true, forbid-unused-anchors: false}
  truthy: {check-keys: false, allowed-values: ["true", "false", "True", "False"], level: error}
```

- **Both YAML tools are necessary.** Only `check-yaml` stops `{<<: 42}` and the same key written
  as `true` and `True`. Only yamllint stops a key repeated after a merge, `no` read as false,
  and the initial zero.
- **An ID with an initial zero needs quotes.** Terraform `yamldecode` and ruamel turn the example
  value `012345678901` into `12345678901`. PyYAML keeps it as text. Terraform also accepts duplicate
  keys without an error.
- **Report only:** `MD011`, `MD042`, `MD052`, and `MD053`. They also fail
  on valid text, such as `[a][b]` or `[back](#)`.
- **Rejected:** `MD051`, because lychee finds the same headings and also those in other files; all
  the style rules; `vendor.azure-pipelines`, which rejects valid files; and
  `check.py` of `internal-json`, which finds no other defect in real files.
- **Mermaid: nothing now.** The official parser accepts all our diagrams.
- **lychee can give a false pass.** Without `--hidden` it skips hidden folders. It also accepts a
  link to a file that exists on disk but is not in Git. Only a clean checkout, such as CI, finds it.
- **Not checked:** external links. They need the network and fail for reasons outside the change.
- **CloudFormation tags**, such as `!Ref`, fail in `check-yaml`. Today only two test fixtures here
  have them. A repository with real templates needs an exclusion.

#### Applied In The Trial Branches

Applied on 2026-12-31 in the trial branches, as configuration only. Each new hook was tried on a wrong
case, and almost all on a valid one. `gpt-6.3-astra` challenged the result, and the corrections are
included. The setup must keep these facts:

- **Every old error in a file that changes stops the commit.** This is intended now (R3).
- **Checkov can pass without a resource that its rules concern.** It skips hidden folders unless
  `CKV_IGNORE_HIDDEN_DIRECTORIES=false` is set, so the setup must set it, and exclude `.terraform`.
- **lychee comes from the PyPI package `lychee-bin` 0.24.2**, published by the `lycheeverse`
  organization. The official hook downloads its installer from a branch, without a fixed version.
- **lychee reads the list of files as patterns.** A file with `[` in its name was skipped, and a
  name with an accent stopped the check. The hook handles both.
- **A schema that changes alone starts its check.** The hook reads the data file in every case.

Known gaps of the hooks at commit. The complete verification reads all files and must close the first
two:

- A change only to `.tflint.hcl`, `.yamllint.yaml`, `.markdownlint-cli2.jsonc`, or `zizmor.yml` does
  not check the other files.
- `terraform_validate` does not start when only a `.tftest.hcl` file changes.
- Not read: `.tf.json`, `.markdown`, and `.MD` files, and `.tfvars` files with another name. If a
  repository has them, the setup must report the gap.

#### Dockerfile Rules

Accepted on 2027-01-02 (R13). Tried on copies of real Dockerfiles. A review with a second model removed
the rules that also stop correct code: 100 of 102 example files gave the expected result, and the other
2 are known limits.

| Tool | Where | Blocks |
| --- | --- | --- |
| hadolint 2.19.0, hook `AleksaC/hadolint-py` at `ed73016268dc57cc9997c54d806c4463a31a98b3`, with ShellCheck inside. No Docker needed | Pre-commit and CI | `DL1000`, `DL3006`, `DL3007`, `DL3011`, `DL3012`, `DL3013`, `DL3016`, `DL3022`, `DL3023`, `DL3024`, `DL3028`, `DL3043`, `DL3061`, `DL3062`, `DL3063`, `DL3064`, `DL3068`, `DL3069`, `DL3070`, `DL4003`, `DL4004`, `DL4006`, and `SC*` with severity error or warning |
| Checkov 3.4.20, already chosen for Terraform | CI | `CKV2_DOCKER_2` to `CKV2_DOCKER_17`: signature or certificate verification turned off, and a password in a layer |
| `check-compose-spec` of check-jsonschema | Pre-commit and CI | A Compose file with a wrong field |

- **Report only:** `DL3000`, `DL3002`, `DL3004`, `DL3014`, `DL3020`, `DL3021`, `DL3025`, `DL3027`,
  `DL3029`, `DL3030`, `DL3034`, `DL3035`, `DL3038`, `DL3044`, `DL3045`, `DL3046`, `DL3059`, `DL3067`,
  `DL4000`, the size rules `DL3009`, `DL3010`, `DL3015`, `DL3019`, `DL3032`, `DL3036`, `DL3040`,
  `DL3042`, and `DL3060`, `CKV_DOCKER_1`, `_3`, and `_8`, two digest policies of our own, and the Docker
  build checks `UndefinedVar`, `UndefinedArgInFrom`, `InvalidDefaultArgInFrom`, and `CopyIgnoredFile`.
  The build checks need Docker, so the verifier does not run them.
- **Rejected:** `DL1001`, `DL3001`, `DL3003`, `DL3008`, `DL3018`, `DL3026`, `DL3033`, `DL3037`,
  `DL3041`, `DL3047`, `DL3048`, `DL3049` to `DL3056`, `DL3057`, `DL3058`, `DL3065`, `DL3066`, `DL4001`,
  `DL4005`, `CKV_DOCKER_2`, `_4` to `_7`, `_9` to `_11`, and `CKV2_DOCKER_1`.
- **The hook must find every name.** Include `Dockerfile-prod`, `prod-Dockerfile`, `*.Dockerfile`, and
  `Containerfile`. A template with `{{...}}` needs an exclusion with a reason.
- **hadolint accepts a wrong key in its configuration.** Check `.hadolint.yaml` with check-jsonschema
  and the schema of the pinned hadolint version.
- **Checkov can stop reading in the middle of a file.** After a heredoc `RUN <<EOF` it ignores the
  rest and passes. It also passes when a policy folder is missing. `prove` must cover both cases.
- **No tool proves the user of the final image, or every digest, from the source.** Check the image
  after the build.
- **Still for the reviewer:** `.dockerignore`, `npx package@latest`, and digests in Compose.

#### Java And Spring Rules

Accepted on 2027-01-02 (R13) as configuration only, **not proven on our code** (R17). A review with a
second model found false alarms and false passes that nobody corrected. Keep them in the recipe as
known limits.

| Tool | Blocks |
| --- | --- |
| `javac`, main code only | `-Xlint:rawtypes,unchecked,finally,fallthrough,lossy-conversions` with `-Werror`. Report only where the project has generated code |
| Error Prone 2.54.0 | The 187 default rules of level ERROR, without `ReturnValueIgnored` and `StringConcatToTextBlock`. In main code also `JavaTimeDefaultTimeZone`, `FutureReturnValueIgnored`, and `SuppressWarningsWithoutExplanation`. Disable all the other warnings |
| PMD 7.31.0 | `EmptyCatchBlock`, `PreserveStackTrace`, `AvoidPrintStackTrace`, `SystemPrintln`, `DoNotExtendJavaLangThrowable`, `CloseResource` (not in tests), `UnusedLocalVariable`, `UnnecessaryBooleanAssertion`, `DetachedTestCase`, `HardCodedCryptoKey`, `InsecureCryptoIv` |
| SpotBugs 4.10.5 with Find Security Bugs 1.14.0, these rules only | `SQL_INJECTION_JPA`, `_JDBC`, `_SPRING_JDBC`, and `_HIBERNATE`; `COMMAND_INJECTION`; `OBJECT_DESERIALIZATION`; `XXE_DOCUMENT`, `_SAXPARSER`, `_XMLREADER`, `_XMLSTREAMREADER`, `_XPATH`, `_DTD_TRANSFORM_FACTORY`, and `_XSLT_TRANSFORM_FACTORY`; `SPEL_INJECTION`; `WEAK_TRUST_MANAGER`; `WEAK_HOSTNAME_VERIFIER`; `CIPHER_INTEGRITY`; `ECB_MODE` |
| ArchUnit 1.5.1, as a test | `contexts` (declared by the team, with the startup package), `noFieldInjection`, `beansHoldNoState`, `noSelfInvokedProxy`, `controllersDoNotUseEntities`, `requestBodiesAreValidated` |

Other pinned parts: maven-pmd-plugin 3.28.0, spotbugs-maven-plugin 4.10.5.0, Gradle plugins
`net.ltgt.errorprone` 5.2.0 and `com.github.spotbugs` 6.5.15, and commons-lang3 3.21.0. Error Prone also
needs `--should-stop=ifError=FLOW`, `-XDcompilePolicy=simple`, and
`-XDaddTypeAnnotationsToSymbol=true`.

- **Report only:** PMD `CognitiveComplexity`, `CyclomaticComplexity`, `NcssCount`,
  `ExcessiveParameterList`, `AvoidCatchingGenericException`, `AvoidThrowingRawExceptionTypes`, and
  `UnitTestShouldIncludeAssert`; ArchUnit cycles.
- **Not adopted:** SpotBugs core rules, NullAway, Spring Modulith, and Checkstyle.
- **Valid code that fails.** Use a suppression with a reason (R4): command output with `SystemPrintln`,
  a test vector with the two crypto rules, a borrowed standard input with `CloseResource`, a public
  helper with `DetachedTestCase`, a deliberate comparison of array identity, a `@Value` read only at
  startup, and a `@NotBlank` text body. Lombok `@SuperBuilder` gives warnings with `-Werror`.
- **False passes.** PMD without the class path misses results and passes on an empty folder. Set
  `skipPmdError=false` and `includeTests=true`. SpotBugs can exit 4 with "0 bugs", and no compiled code
  is a success. Find Security Bugs needs our list of SQL methods for `EntityManager` and `JdbcClient`.
  It does not see a lambda that accepts every host name. `requestBodiesAreValidated` passes on
  generated interfaces.
- **Not covered:** Kotlin, Groovy, custom source sets, sibling modules that do not inherit the
  configuration, and classes outside the base package. Report each one that the repository has.
- **Install only the ArchUnit rules that apply.** A selector without a class fails in a service
  without a web layer. Do not use the frozen store of old errors.
- **Generated code:** match the exact output folder of the build, not each folder named `generated`.
- **Get PMD from a verified file**, without a Docker service: `pmd-dist-7.31.0-bin.zip`, SHA-256
  `bbffa3d79e76af8079b2c879ef47d1dff083f42b15384d08b54b15263c077925`. If the project has no wrapper, use
  a pinned Maven. Do not add a wrapper without a request.

#### Go Rules

Accepted on 2027-01-02 (R13) as configuration only, **not proven on our code** (R17). Review findings
that nobody corrected are below.

golangci-lint v2.16.0, at `4142a21e995c290ebc506d2009f7d12be660f01d`, with `default: none`. It blocks:

| Group | Rules |
| --- | --- |
| Whole linters | `bidichk`, `bodyclose`, `durationcheck`, `gocheckcompilerdirectives`, `gomoddirectives`, `ineffassign`, `makezero`, `nilerr`, `nilnesserr`, `rowserrcheck`, `sqlclosecheck`, `unused` |
| `errcheck` | All, except the clean-up calls `Close`, `Remove`, and `RemoveAll` of the standard library, and response writes |
| `errorlint` | With `errorf: false` |
| `gocritic` | `argOrder`, `badCall`, `badCond`, `badLock`, `badSorting`, `badSyncOnceFunc`, `caseOrder`, `deferInLoop`, `dupArg`, `dupBranchBody`, `externalErrorReassign`, `nilValReturn`, `offBy1`, `returnAfterHttpError`, `sqlQuery`, `truncateCmp`, `uncheckedInlineErr`, `weakCond` |
| `gosec`, with `nosec: true` | `G106`, `G108`, `G109`, `G112`, `G114`, `G201`, `G202`, `G203`, `G303`, `G305`, `G402`, `G403`, `G405`, `G407`, `G408` |
| `govet` | The default rules, and `nilness`, `reflectvaluecompare`, `sortslice`, `unusedwrite`. `inline` is off |
| `nolintlint` | A reason, a rule name, and no useless comment |
| `revive` | `defer` with `recover` and `immediate-recover` |
| `staticcheck` | `SA*`, without `SA1019` and `SA9003` |
| `testifylint` | `error-is-as`, `float-compare`, `formatter`, `go-require`, `suite-broken-parallel`, `suite-dont-use-pkg`, `suite-method-signature`, `suite-subtest-run`, `useless-assert` |
| Outside the linters | `goimports`, `go mod tidy -diff`, and `golangci-lint config verify` |

Settings: `max-issues-per-linter: 0`, `max-same-issues: 0`, `uniq-by-line: false`,
`generated: strict`, `modules-download-mode: readonly`, `GOWORK=off` with one run for each module, and a
full run without `--new-from-rev`. go-arch-lint checks the contexts that the team declares: version 3,
one file for each module.

- **Report only,** in a separate `.golangci.report.yml`: `gocognit` 30, `dupl`, `unparam`, `iface`, clean-up
  errors, `exitAfterDefer`, `SA1019`, `errorlint` on `%w`, `wrapcheck`, `exhaustive`, `nilnil`, `musttag`,
  `errchkjson`, `contextcheck`, `containedctx`, `fatcontext`, `noctx`, `modernize`, `usetesting`,
  `testableexamples`, `nosprintfhostport`, `forbidigo` on `t.Skip`, the other `gosec` rules, a test
  without an assertion, govulncheck 1.11.0, `go test -race -shuffle=on`, gremlins, and diff-cover.
- **Rejected:** style, duplicates, taste, rules for one library, and depguard.
- **False passes.** The hook passes when the configuration is missing or when a nested one wins: pass
  the path of the root file with `-c`. `//nolint:errcheck,nolintlint` and a reason of one dot pass: our
  own suppression check must read them. An excluded folder hides new files: list exact files. Build
  tags and other operating systems are skipped without a message. `fmt --diff` exits 0 on a broken
  file. go-arch-lint does not see other modules or input and output in the domain.
- **A deleted file, `go.work`, or a configuration change does not start the hook.** CI runs all files.
- **Valid code that fails.** Use a suppression with a reason (R4): `errorlint` on a test of identity,
  `G305` with a guard, the message rule of `testifylint`, `nilerr`, `offBy1`, and `deferInLoop`.
- **Never run `go test` on a module that can change a cloud.** Infrastructure tests can start
  `terraform apply`. The verifier does not run Go tests until the user declares a safe command.

#### Python And Bash Rules

Accepted on 2027-01-02 (R13). This completes D26: every rule of the official lists of
Ruff 0.15.11, pytest 9.0.3, and ShellCheck 0.12.0, of our skills, and of the PEP 8 and Google
guides has a verifier or a reason to reject it.

| Decision | Rules |
| --- | --- |
| Block, Ruff: 65 new exact codes | 26 `PLE`; `B002`, `B003`, `B008`, `B016`, `B021`, `B022`, `B029`, `B032`, `B035`, `B039`; `RUF006`, `RUF008`, `RUF009`, `RUF016`, `RUF024`, `RUF026`, `RUF030`, `RUF049`, `RUF053`; `PLW0128`, `PLW0177`, `PLW0245`, `PLW1501`, `PLW1507`, `PLW2101`; `S323`, `S501` to `S504`, `S507`; `PGH005`, `PT010`, `PT025`; `EXE004`, `EXE005`, `G101`, `T100`, `UP005` |
| Block, ast-grep: `urlopen` without a timeout | Ruff `S113` does not see `urllib` |
| Block, ast-grep: `curl` or `wget` with a direct pipe to a shell | ShellCheck does not find it |
| Block, pytest: a test that returns a value | `error::pytest.PytestReturnNotNoneWarning` |
| Block, ShellCheck `deprecate-which` | `which` is not a standard command |
| Report | 62 codes that also find correct code, and `ARG001`, `PLW2901`, `TRY301`, `RET502`, `RET503`, `SIM115`, `RUF043` |

- The draft recipes in the [candidate bundle](creator-plan.md#where-the-material-is) have the exact
  list of the `PLE` codes.
- `B008` and `RUF009` need `extend-immutable-calls`. Without it they stop correct code.
- Add the codes to the `select` list. In a separate file, `extend-select` also turns on the default
  rules of Ruff and gives false results.
- A test that hangs: pytest prints the place after 120 seconds, and the CI job limit stops it.
  `faulthandler_exit_on_timeout` is rejected: it skips the cleanup of the test.
- ShellCheck must read the dialect from the shebang, without `-s bash`, and must also receive
  scripts without the `.sh` extension. A sourced fragment declares its dialect.
- pylint is rejected: ast-grep finds the same 4 defects in less than one second.
- Of 397 rules in our Python and Bash skills, 53 have a blocking tool, and only 15 of these are
  checked in full. 305 need a person or a skill. So these skills cannot be removed.

Not proven: 7 report-only codes have no failing case of our own, and the ast-grep rules did not run
inside pre-commit.

#### Report Only Python Codes

These Ruff codes only report. They run with a separate configuration and `ruff check --exit-zero`, and the
file needs the same `extend-immutable-calls` list as the blocking rules. The codes from `BLE001` to
`PLR0915` come from D20 and from the table in [Report Only](#report-only): size, complexity, and two older codes.

```text
ARG001
BLE001 PT011
C901 PLR0912 PLR0913 PLR0915
ASYNC100 ASYNC210 ASYNC212 ASYNC220 ASYNC221 ASYNC222 ASYNC230 ASYNC240 ASYNC250 ASYNC251
B005 B019 B020 B025 B026 B030 B031 B033 B034
DTZ002 DTZ003 DTZ004 DTZ005 DTZ006
EXE003 LOG001 LOG007 LOG014 PIE794 PIE796
PLE0101 PLE0308 PLE0604 PLE0605 PLE0643 PLE0704 PLE1300 PLE1310
PLR0124 PLR0133 PLW0127 PLW0129 PLW1508 PLW2901 PT014 PT028
RET502 RET503 RUF018 RUF032 RUF033 RUF034 RUF043 RUF060 RUF064
S103 S302 S305 S306 S608 S612 S701
SIM115 SIM220 SIM221 SIM222 SIM223 TRY301
```

### What Each Other Language Needs

| Language | State on 2027-01-02 |
| --- | --- |
| Python, Bash | Selected, tried, and accepted |
| Node.js and TypeScript | Selected, tried, and accepted |
| GitHub Actions, Terraform, Markdown, JSON, YAML | Selected, tried, and accepted |
| Dockerfile | Selected, tried on copies, and accepted. No recipe yet |
| Java and Spring, Go | Selected and accepted. Configuration only, not proven. No recipe yet |
| Bun | Deferred. Real code is necessary |

### What Remains For The Product

| Check | Why no tool covers it | Evidence |
| --- | --- | --- |
| Each tool read every file that it must read. Only in `prove` (R12) | Each tool knows only its own list | Pyright read 10 of 69 files without a warning, because it skips hidden folders |
| Executable script without any `set` line | No ShellCheck rule. A checker with `set -u` is valid | 0 here. It found one real case in the trials |
| Suppression without a reason | ShellCheck recommends a reason but does not enforce it. For Python, `noqaexplain` exists, but it has one star and its own format | About 80 comments here |

The same checks apply to Oxlint, `tsc`, and dependency-cruiser.

The prototype for strict mode also fails on real code. It reports 11 of 12 scripts, and 7 of
them use the stronger `set -Eeuo pipefail`. Test each check on real code, not only on examples.

### Real Defects Found

The rules found real defects in every repository of the trials. The defects of the private
repositories are not listed here. These are the general forms, and they explain why the rules exist:

| Form of the defect | Found by |
| --- | --- |
| A command in an `if` turns off `set -e`, so a later failure is a success. Found in `import-manifest-runner.sh` of this repository, and corrected on 2026-12-31 with a test | `SC2310`, and reading |
| A script continues after a failed step that protects the next one | Reading |
| A failed cloud call looks like an empty list | Reading |
| A pipe with `grep -q` and `pipefail` gives a wrong answer some of the time | ShellCheck `SC2337` |
| A child process or an HTTP request has no time limit | Oxlint `no-restricted-imports`, ast-grep |
| `new Map()` without types becomes `any` and hides wrong data | Oxlint `no-unsafe-*` |
| Test files that the type check never reads have type errors | `tsc` with the complete `include` |
| A workflow or a script points to a file that does not exist | Reading |
| Workflow input runs as shell code | zizmor `template-injection` |
| A download goes directly to a shell, and a failure is hidden | hadolint `DL4006` |
| The server time gets the label of another time zone | Error Prone |
| A cloud runtime is retired | TFLint plugin |

Since 2026-12-02, GitHub blocks `pull_request_target` by default in affected public repositories. The
title check of this repository now uses the `pull_request` trigger.

### Lessons From The Corrections

The trials also corrected code. Each correction was red before and green after, and two judges reviewed
it. The corrections are product code, so the setup does not copy them. The
[corrections guide](creator-plan.md#corrections-guide) turns them into general instructions.

- **Compare the output before and after, not only the tests.** One correction of a generator silently
  changed the result for one record. A judge found it.
- **Correct the generator too.** Otherwise the next run removes the correction.
- **A correction can add a new failure.** A time limit on a slow check can stop the operator after the
  data is already published.

## Trial Results

Measured on 2026-12-31 in two branches with configuration only, one in repository A and one in
repository B, and by reading this repository. The checks were Python, Bash, TypeScript, Terraform, and
text formats. The general results are:

- **ast-grep skips hidden folders by default.** With `--no-ignore hidden` it also reads `.github/`, and
  the number of results grew ten times.
- **A new context passes without `exhaustive = True`** in import-linter.
- **Node.js hooks cannot run in a CI image without Node.js.** The image `pre-commit-terraform`
  v1.105.0 does not install it. The new workflow does not use that image.
- **The hooks fail on every old error.** A pull request that installs the setup can be red until the
  old errors are corrected.
- **An old pre-commit filter can skip most of a repository.** In repository A, almost all Python errors
  were in a folder that the hooks ignored.
- **Too many alarms.** `TID251` on `os.environ` and `T201` need the layers or the file list of each
  project, so they are not in the first set.

## Rules Ready To Leave The Skills

None on 2027-01-01. D16 asks for three things, and the third is false for every language: the
control does not run yet in each repository that uses it. The tables above have 122 rules in
7 languages:

| Language | Rules | Candidates, marked Tool | Why they stay today |
| --- | --- | --- | --- |
| Python | 31 | 7 | The rules are chosen, but are not installed in the repositories |
| Bash | 23 | 10 | The same. The POSIX rule also needs the declared dialect: today the runner forces Bash |
| Node.js and TypeScript | 20 | 9 | They run only in the trial branches, not merged |
| Bun | 7 | 2 | Deferred (R7) |
| Terraform | 18 | 8 | Three of them are off by default. The list waits for the setup skill |
| Java | 16 | 7 | Our checks are not installed in any repository |
| Go | 7 | 2 | The same |

The other 77 rules stay also after the installation:

- **Partial** and **Custom**: only the part that a control proves can leave. The judgment stays.
- **CI**: the proof needs the installed project, so the agent still needs the instruction.
- **Skill**: it is judgment.

A candidate leaves after the merge in each repository of its language, one language at a
time. Keep it if the message of the tool does not say how to correct the code.

## What Does Not Move

- How to choose tests, boundaries, and the dialect.
- Safe changes: plan, confirmation, dry run, and the final report.
- Trust in the data, and failure policies.
- Rules about how the agent works and reports.

## Conflicts Found

- **Marking old errors.** PY-N04 forbids `noqa` without a reason. A ratchet that adds
  `noqa` to each old error breaks that rule. The first version blocks old errors too
  (R3), and a false alarm gets a suppression with a reason (R4).
- **Checkers inside skills.** `internal-bash`, `internal-json`, `internal-makefile`,
  `internal-markdown`, and `internal-yaml` contain their own checker. Some also contain
  their own rules. With D19, these rules move to the repository configuration.
- **Shared pre-commit file.** Solved by D40: `local-sync-repos` no longer copies it, and the setup
  skill will own it.
- **Order of the arguments in a Terraform variable.** Decided (D21): `type`, then
  `description`, as in `internal-tf`. The imported Terraform skill asks for the opposite.
- **Limits on size and complexity.** Decided (D20): report them, do not block. A fixed
  limit blocks code that nobody proved wrong. With the default limits, Ruff reports
  many errors in every repository.
- **Coverage threshold.** The skills say that line coverage is not the goal. Use it as a
  signal, not as a gate.

## Evidence

Read on 2026-12-31. The main agent read the internal skills of each language with their
references. It only searched, and did not fully read, `internal-terraform-import`, the
Bash references about tests, output, and templates, and the imported Go and Terraform
skills. Ruff rules were looked up in version 0.15.11. Other rule names were found in the
official source. ShellCheck, TFLint, Oxlint, Bun, import-linter 2.18,
dependency-cruiser 18.9.1, and ast-grep 0.51.4 were run. On 2027-01-01 the Java and Go tools ran on small
examples and on copies, not in an installed setup. The hooks were run with pre-commit on
temporary copies of the two branches. gpt-6.3-astra
compared the tables with the skills. The main agent checked its findings in the files and
added them.

A clean Claude Opus 5.6 agent searched the best rules in public sources only. See its
[report](../../sources/2026-12-31-best-rules-research.md). It ran nothing. It found no study that
proves that structure rules
reduce the errors of agents. gpt-6.3-astra then challenged the proposal for our own tool
and did not repeat the measures.
