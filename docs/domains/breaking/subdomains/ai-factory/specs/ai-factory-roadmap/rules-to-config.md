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

## Verification Workflow

One rule has one home, and three moments run it:

| Moment | What runs | In this repository today | Blocks |
| --- | --- | --- | --- |
| Commit | Fast checks on the changed files | `pre-commit` | The commit, if the person installed the hook |
| Before "done" | The complete check: all files, linters, and tests | `./validate-code.sh` | Nothing by itself |
| Pull request | The same complete check, plus `pre-commit` on all files | `_code-analysis.yml`, `_pre-commit.yml` | The check turns red, but `main` does not require it yet (D4) |

The rules live in `pyproject.toml`, `pytest.ini`, and the equivalent file of each tool. The
three moments only run the tools. Our product will run in the same moments, for the gaps.

A rule enters only after these steps:

1. Find an existing tool that has the rule.
2. Run it on one valid case and one wrong case.
3. Run it on real code, and open the findings: real defects or noise.
4. Compare the files that it read with `git ls-files`.
5. Then choose: block, report only, or reject. If no tool passes step 1, the rule is a
   candidate for the product.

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
| Request without a timeout | Partial | Ruff `S113`. It does not see `urllib`: an ast-grep rule is [proposed](#python-and-bash-rules-proposed) |
| Type hints on public signatures | Partial | Pyright finds wrong types. The selection rejects Ruff `ANN*`, so a missing hint passes |
| Suppression without a code, or without use | Tool | Ruff `PGH003`, `PGH004`, `RUF100` |
| Suppression without a written reason | Custom | |
| Commented-out code, unused names | Partial | Ruff `F401`, `F841`. The selection rejects `ERA001`, so commented-out code passes |
| `noqa` on an unused import, also with a reason | Tool | Run Ruff `F401` with `--ignore-noqa`. It reports 27 imports in finops |
| Module name with a hyphen | Tool | Ruff `N999` |
| Blocking call in async code | Partial | Ruff `ASYNC*`, report only: all these rules also find correct code |
| Test that passes for the wrong reason | Partial | Ruff `B017`. `PT011` only reports. `PGH005`, `PT010`, and `PT025` are [proposed](#python-and-bash-rules-proposed) |
| Duplicate keys that disappear | Partial | Ruff `F601`. `B035` is [proposed](#python-and-bash-rules-proposed) |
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
| Backticks, `[ ]` in Bash | Partial | ShellCheck `SC2006`. `SC2292` is rejected here, but finops and `eng-aws` enable it |
| Variable in the `printf` format | Tool | ShellCheck `SC2059` |
| Indentation | Tool | shfmt, with `.editorconfig` |
| Final newline | Tool | Hook `end-of-file-fixer`, now commented out |
| Executable bit and shebang agree | Tool | Two hooks of `pre-commit-hooks`. Only one is on; the other gives mostly noise |
| Hidden failure in a condition or an assignment | Partial | ShellCheck `SC2155`, and `SC2310`, optional |
| `rm -rf` on a variable | Partial | ShellCheck `SC2115` finds one form. `--` needs a custom check |
| `set -euo pipefail` in executed Bash, `set -eu` in POSIX `sh` | Custom | ShellCheck does not find it |
| `eval`, `bash -c` with untrusted text, commands built as strings | Partial | An ast-grep report rule for `eval` is [proposed](#python-and-bash-rules-proposed). Trust in the text stays in the skill |
| Downloaded code that runs without verification, fixed temporary files | Partial | An ast-grep rule for `curl ... \| sh` is [proposed](#python-and-bash-rules-proposed). A saved file needs a person |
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
| User input in `exec()` | Partial | `no-restricted-imports` on `node:child_process`, so the code uses one wrapper. `detect-child-process` missed `spawn` with `shell: true` |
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
| No focused or skipped tests | Tool | `no-restricted-properties` on `test`, `it`, and `describe`. `test.skip` passes also with `CI=true`. The `jest/` and `vitest/` rules of Oxlint report nothing on `bun:test` |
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
| Network open to everyone, weak encryption | CI | Checkov, [19 rules proposed](#terraform-rules-proposed) |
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
| Java | ArchUnit with `ensureAllClassesAreContainedInArchitecture`. Spring Modulith for Spring Boot | Not tried: no Java in the three repositories |
| Go | `internal/` folders and the compiler first, then go-arch-lint | Not tried: no Go in the three repositories |
| Terraform | No boundary tool found | Module paths and state links need a custom rule |
| Bash | No boundary tool found | `source` paths need a custom rule |

Trial results, in the two `anti-slop-checks` branches:

| Repository | Configuration | Result |
| --- | --- | --- |
| finops, dashboard | `.dependency-cruiser.json` | One real error: `src/theme.ts` imports `src/mock/data.ts`. A forbidden import and a new folder `src/utils` were blocked. A valid import passed |
| eng-aws, `tools/` | `.importlinter` | No error. A forbidden import was blocked in a copy |
| eng-aws, `.github/actions` | None works today | import-linter passes with 0 links read. A prototype found 5 links between actions, made with `sys.path` |

Both repositories already describe their contexts in prose: `CONTEXT-MAP.md` in `eng-aws`
and `GLOSSARY-MAP.md` in finops. A tool cannot read them. The user accepted D23: declare
the contexts in the configuration of the tool of each language, without a new format, and
start with one allowed and one forbidden dependency.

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
- A test without an assertion asks for a review. The ast-grep rules found 6 tests in
  finops, 2 Python tests and 2 Terraform `run` blocks in `eng-aws`, and none here. The
  Python tests read by hand prove that a valid input raises no error, so they are valid.
- StrykerJS has no limit by default, and gremlins can pass when it proves nothing. Set the
  limit.
- `terraform test` uses `apply` by default. In `eng-aws`, most `run` blocks set
  `command = plan`.
- Open conflict: the research recommends Bats for Bash. The Bash skills forbid it.

## Existing Violations

The user accepted D7 on 2026-12-31. The first proposal counted the errors for each file and rule.
It was wrong: the AI factory source, section 5.3, asks to compare each occurrence. In a
test on finops, one fixed error and one new error kept the total at 261, so a count saw no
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

Do not use `base.sha` on a pull request: in 4 of 28 runs in `eng-aws` it was older than the real base.
If the base is missing, the check fails.

## Our Own Tool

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
- `eng-aws` already has about 5,800 lines of its own checks. A universal tool adds
  maintenance.

The research agent said not to build a tool now, and gpt-6.3-astra prefers separate pieces.
The user chose one product with a strict entry rule. If few checks remain when the catalog is
complete, D22 keeps the small scripts instead.

The prototypes are in [prototypes](prototypes/). They are evidence, not final code:

| Prototype | Run it from the `prototypes` folder |
| --- | --- |
| `ast-grep/`, the 7 rules with their examples | `cd ast-grep && ast-grep test --skip-snapshot-tests`. To scan a repository, add `--no-ignore hidden` |
| `compare_findings.py`, the comparison for Ruff, TFLint, yamllint, and zizmor | `python3 compare_findings_cases.py`, with the four tools in the path. The cases for each known limit say so |
| `action_links.py`, links made with `sys.path` | Run it from the root of `eng-aws`. Ignore the links to `ci-validation-runtime`, the shared code: 5 links remain |

## Rules Selected From The Internet

Checked on 2026-12-31 with claude-opus-5.6, for this repository first: 168 Python files and 12
Bash scripts of our own. Style rules, duplicates, and rules with
only false alarms are out. The full official lists that D26 requires are in
[Python And Bash Rules Proposed](#python-and-bash-rules-proposed).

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

Effect of the pre-commit change, measured on the 18 repositories next to this one:

- ShellCheck 0.12 adds `SC2337` errors in 4: `eng-aws-authorization-v2`, `eng-aws-governance`,
  `eng-cloud-strategy-hub`, and `eng-github-authorization-v2`.
- Without `--severity=warning`, 7 more have findings: `eng-aws-authorization`,
  `eng-azure-authorization`, `eng-azure-governance`, `eng-gcp-authorization`,
  `eng-gcp-governance`, `eng-github-authorization`, and `org-infra`.

### Block

| Language | Rules | Findings here |
| --- | --- | --- |
| Python, silent failures | `E722`, `S110`, `S112`, `PLW1510` | 15 `PLW1510`. The 11 opened already handle the result: add `check=False` |
| Python, unsafe calls | `S602`, `S604`, `S605`, `S307`, `S301`, `S113`, `S506` | 0 |
| Python, code or test without effect | `B015`, `B017`, `B018`, `PLW0133` | 0 |
| Python, shared state and lost exception | `B006`, `B012` | 0 |
| Python, suppressions | `PGH003`, `PGH004`, `RUF100`, `RUF102`, `RUF103` | 3 `RUF100`, all real |
| pytest | `strict_config`, `strict_markers`, `strict_xfail`, `empty_parameter_set_mark = fail_at_collect` | 0. Do not use `strict = true`: it breaks the collection of `test_skill_eval.py` |
| Bash | All ShellCheck default rules at full severity, version 0.12, with `SC2337` | 0 here. 4 `SC2337` in `eng-aws` |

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

Selected on 2026-12-31 on the `anti-slop-checks` branch of `cloud-strategy-finops`. The user
accepted it on the same day (D32). It is [applied there](#applied-in-finops), without a commit.
No repository has Bun code, so the Bun rules ran only on small examples.

**Main result:** coverage comes first here too. Before the change, Oxlint read 35 of 38 own files
and `tsc` read 34 of 37. No workflow of that repository runs npm, `tsc`, or the tests.

| Rule to block | Applies to | Defect that it stops | Findings |
| --- | --- | --- | --- |
| Every own file is in Oxlint and in a `tsconfig.json` | Both | Code that nobody checks | 4 real type errors in `check.test.ts` |
| `unicorn/no-abusive-eslint-disable` | Both | One comment that disables all rules | 0 |
| `typescript/return-await` with `in-try-catch` | Both | An error that escapes from `catch` | 0 |
| `no-restricted-imports` on `child_process`, off in tests | Both | A process without a time limit, or with shell input | 1 real, `sync.ts:2` |
| `no-empty-function`, off in tests | Both | `.catch(() => {})` | 0 |
| `noFallthroughCasesInSwitch` | Both | The wrong branch runs | 0 |
| `expect.requireAssertions` | Vitest | A test without an assertion | 0 in 101 tests |
| `min-release-age` and `strict-allow-scripts` | npm | A new malicious package | `esbuild` is allowed, `fsevents` is denied (D32) |
| `no-restricted-properties` on `.only` and `.skip` | Bun | Tests that silently do not run | No code |

- Report only: `no-unsafe-type-assertion` (6 findings, 2 real), knip, and random test order.
- Rejected: `noUncheckedIndexedAccess` (103 errors, no real defect in those opened),
  `exactOptionalPropertyTypes`, `noPropertyAccessFromIndexSignature`, `no-non-null-assertion`,
  `no-unnecessary-condition`, `strict-boolean-expressions`, `require-await`,
  `no-conditional-expect`, `strict-void-return`, and Biome.
- Not verified: `bun audit`, random order in Bun, StrykerJS, and any rule on real Bun code.

#### Applied In finops

Applied on 2026-12-31 in the `anti-slop-checks` worktree, configuration only, without a commit.
The Oxlint, `tsc`, Vitest, and npm rules failed on a wrong case. They passed on a valid case,
except where the limits below say otherwise.

| Check | Before | After |
| --- | --- | --- |
| Oxlint, own files read | 35 of 38 | 38 of 38 |
| Oxlint, findings | 33 | 39: 8 more in `sync.ts` and `sync.test.ts`, 2 fewer because `no-conditional-expect` is rejected |
| `tsc` | Passes, 34 of 37 files | Fails with the 4 real errors in `check.test.ts`, 37 of 37 files |
| Vitest | 1 failed, 100 passed | Same |
| `vite build` | Fails, the December CSV is not in the list | Same |
| dependency-cruiser and knip | 1 error, and exit 1 | Same |

- **`npm run build` now stops at `tsc`.** Its `tsc` step reads the tests too. The build stays
  broken after the CSV is corrected, until the 4 type errors are corrected.
- **The Oxlint configuration is now in the root.** Oxlint rejects paths that contain `..`, so it
  cannot read the other files from the dashboard folder.
- **A root `tsconfig.json` is necessary.** Without it, `sync.test.ts` gives 190 findings, almost
  all false, because the types do not resolve.
- **Two exceptions, accepted by the user later the same day:** `typescript/no-unsafe-*` is off in
  JavaScript files, which have no types, and `test()` of `node:test` can stay without `await`.
  They remove about 110 findings in `site_template.test.cjs`.
- `gpt-6.3-astra` reviewed the configuration by reading only. It did not repeat the measurements.

Limits that the trial found:

- **Old npm ignores both settings, without a failure.** In the versions tried, `min-release-age`
  works from npm 11.10.0 and `strict-allow-scripts` from 11.16.0. The user chose to require the
  latest LTS: Node.js `^26.15.1` and npm `>=11.21.3`, in `engines` with `engine-strict=true`.
  Node.js 24 and npm 11.4.2 now fail, and the clean install passes with npm 11.21.3 and 12.2.3.
- **`npm ci` does not check `min-release-age`.** It installs a new version that is already in the
  lockfile. The setting protects only the moment when a person adds or updates a package.
- **`esbuild` is allowed for one version.** Each update of `esbuild` needs a new approval.
- **`no-restricted-imports` does not see `require('child_process')`,** or an import with a
  computed name. The rule is also off in tests, where `check.test.ts:58` starts npm without a
  time limit.
- **`return-await` with `in-try-catch` also reports a harmless `return await`** outside `try`. The
  option `error-handling-correctness-only` found the real defect without this false alarm.
- **`expect.requireAssertions` needs only one assertion.** It does not see a second one that is
  skipped.
- **The pre-commit hooks now cover the same files as the tools.** `oxlint` starts for every
  JavaScript and TypeScript file and for its configuration, and a `tsc` hook exists. Before, a
  change to `sync.ts` alone skipped Oxlint. Both hooks fail until the old errors are corrected.

#### GitHub Actions Rules Proposed

Accepted on 2026-12-31 (D38) and [applied in eng-aws](#applied-in-eng-aws-and-finops). Measured on 199 workflows and 37
composite actions in 19 repositories, with actionlint 1.7.12, zizmor 1.30.1, and
check-jsonschema 0.40.0. `gpt-6.3-astra` challenged the selection, and the corrections are
included. Each rule was tried on a wrong and a valid case.

| Rule to block | Defect that it stops | Findings |
| --- | --- | --- |
| actionlint, default rules | Broken workflow, wrong input, bad shell | 5 empty workflows in `devopslab-infra`, 5 ShellCheck findings |
| zizmor with `--min-confidence medium --strict-collection`, without `self-repository` | Input text that runs as code, token with too many permissions, action without a fixed version | 12 `template-injection` and 14 `github-app`, each in 3 repositories |
| check-jsonschema, `custom.github-workflows-require-timeout` | A job that can run for 6 hours | 81 of 300 jobs |

- **Report only:** the zizmor findings with low confidence: `artipacked` (77), `github-env` (23),
  and 22 `template-injection`. The confidence filter hides them, so the report needs a second run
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

#### Terraform Rules Proposed

Accepted on 2026-12-31 (D39) and [applied in eng-aws](#applied-in-eng-aws-and-finops). Measured on 157 folders in 15
repositories, with TFLint 0.66.0 and Checkov 3.4.20.

| Rule to block | Defect that it stops | Findings |
| --- | --- | --- |
| `terraform fmt -check` and `terraform validate` | Format and broken code | `validate` not measured, because it needs `init` |
| TFLint preset `all`, without `terraform_standard_module_structure` | Missing type, description, or version; unused code | 1,067. The largest groups are 309 unused declarations, all in `devopslab-infra`, and 495 missing descriptions |
| TFLint plugin of each cloud that the repository uses, without credentials | Values that the cloud rejects, retired runtimes | 2 real: `nodejs20.x` in `eng-aws-governance` |
| 19 Checkov rules, listed below | Network open to everyone, public storage, missing encryption or logs | 4 |

The 19 Checkov rules are `CKV_AWS_16`, `17`, `20`, `24`, `25`, `36`, `53`, `54`, `55`, `56`, `57`,
`277`, `CKV2_AWS_6`, `CKV_AZURE_10`, `44`, `190`, `CKV2_AZURE_47`, and `CKV_GCP_2`, `28`.

- **Report only:** all other Checkov rules. They give 362 findings, 260 without the repeated
  modules, and most are preferences, such as customer keys or one year of logs.
- **`CKV_AWS_110`, privilege escalation, stays in the report.** It finds
  `iam:CreatePolicyVersion`, but it does not see `iam:PutRolePolicy` with
  `iam:AttachRolePolicy`. Its only finding is a role that must manage IAM.
- **Checkov can give a false pass.** If the only file does not parse, it exits 0. With
  `CKV_PARSE_ERROR_FAIL=true` it exits 1. The setup must always set this variable.
- **Checkov can compare with the base branch (D7).** Its baseline ignored an old finding on moved
  lines and failed on a new one. It compares the resource and the rule, not the line. Create the
  baseline from the base branch at each run, and do not store it.
- **TFLint, zizmor, actionlint, and check-jsonschema have no comparison.** Our prototype supports
  Ruff only. Two existing tools were tried and [do not replace it](#existing-violations).
- **One repository can use two clouds.** `eng-finops` has AWS and Azure, and
  `eng-gcp-authorization` has Google and Azure. Install every plugin that applies.
- **Checkov, not Trivy.** Checkov has the baseline and an exception with a reason. Trivy had
  compromised releases in March 2026. We did not compare the two on our code.
- **Not worth a check of our own:** `type = any` (3 cases), `default = ""` (19), and
  `ignore_changes = all` and `nonsensitive()` (0).

#### Markdown, JSON, And YAML Rules Proposed

Accepted on 2026-12-31 (D42) and [applied in both trial branches](#applied-in-eng-aws-and-finops).
Measured on 1,399 Markdown, 1,146 JSON, and 1,159 YAML files in 19 repositories, without vendor files but with our own skills. The
tools were pre-commit-hooks 6.0.0, yamllint 1.38.0, markdownlint-cli2 0.25.0, lychee 0.25.0, and
check-jsonschema 0.40.0. `gpt-6.3-astra` challenged the selection, and the corrections are
included.

| Language | Rule to block | Defect that it stops | Findings |
| --- | --- | --- | --- |
| Markdown | `MD056` | A table row with too many or too few cells. The extra text disappears | 3 rows in 2 files |
| Markdown | lychee, local files and headings only | A link to a missing file or heading | 24, of which 12 in one README of `eng-cloud-strategy-hub` and 4 here. One is probably a placeholder |
| JSON | `check-json` | Broken syntax and duplicate keys | 1, a Terraform template in `devopslab-infra` to exclude |
| JSON and YAML | check-jsonschema, only where the repository has its own schema, and `vendor.dependabot` | A wrong or missing field | 0 |
| YAML | `check-yaml -m` | Broken syntax, duplicate keys, unknown tags | 1, a template in `devopslab-infra` to exclude |
| YAML | yamllint, only the 5 rules below | A value that changes meaning without an error | 52 account IDs with an initial zero and without quotes, in 4 `platforms.yaml` files |

The counts leave out the files that are wrong on purpose, such as test fixtures. The yamllint
rules are:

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
- **The account IDs are a risk, not a proven failure.** Terraform `yamldecode` and ruamel turn
  `012345678901` into `12345678901`. PyYAML, which our scripts use, keeps all the current IDs as
  text. We found no Terraform file that reads them. Terraform also accepts duplicate keys without
  an error.
- **Report only:** `MD011`, `MD042`, `MD052`, and `MD053`. They have 0 findings, but they also fail
  on valid text, such as `[a][b]` or `[back](#)`.
- **Rejected:** `MD051`, because lychee finds the same 5 headings and also those in other files; all
  the style rules, which give 2,963 Markdown and 9,365 YAML findings with the default rules (`MD013`
  and `MD060` already excluded); `vendor.azure-pipelines`, which rejects 4 of 4 files; and
  `check.py` of `internal-json`, which finds no other defect in real files.
- **Mermaid: nothing now.** The official parser accepts all 82 diagrams.
- **lychee can give a false pass.** Without `--hidden` it skips hidden folders. It also accepts a
  link to a file that exists on disk but is not in Git. Only a clean checkout, such as CI, finds it.
- **Not checked:** external links. They need the network and fail for reasons outside the change.
- **CloudFormation tags**, such as `!Ref`, fail in `check-yaml`. Today only two test fixtures here
  have them. A repository with real templates needs an exclusion.

#### Applied In eng-aws And finops

Applied on 2026-12-31 in the `anti-slop-checks` branches, without a commit. Only configuration
changed. Each new hook was tried on a wrong case, and almost all on a valid one.
`gpt-6.3-astra` challenged the result, and the corrections are included.

| Repository | New hooks | Old errors that they find |
| --- | --- | --- |
| `eng-aws` | zizmor, workflow time limits, Dependabot schema, yamllint, `MD056`, lychee, Checkov with the 13 AWS rules, and the `aws` plugin of TFLint | 13 account IDs without quotes, 6 zizmor findings, 4 TFLint findings that were already known |
| `finops` | yamllint, `MD056`, lychee, and the schemas of `memberships.yaml` and `exports.json` | 13 account IDs without quotes |

- **A commit that changes one of those files fails on its old errors.** D7 is not applied yet.
- **The zizmor findings** are 4 short waiting times in `dependabot.yml` and 2 `dangerous-triggers`.
- **Checkov passes, but no resource in `eng-aws` concerns the 13 rules.** With all the rules, it
  reads 125 resources. It skips hidden folders unless `CKV_IGNORE_HIDDEN_DIRECTORIES=false` is set,
  so the setup must set it, and exclude `.terraform`.
- **lychee comes from the PyPI package `lychee-bin` 0.24.2**, published by the `lycheeverse`
  organization. The official hook downloads its installer from a branch, without a fixed version.
- **lychee reads the list of files as patterns.** A file with `[` in its name was skipped, and a
  name with an accent stopped the check. The hook now handles both.
- **A schema that changes alone starts its check.** The hook reads the data file in every case.

Known gaps, left open because no current file needs them or CI reads all files:

- A change only to `.tflint.hcl`, `.yamllint.yaml`, `.markdownlint-cli2.jsonc`, or `zizmor.yml` does
  not check the other files at commit. A run on all files does.
- `terraform_validate` does not start when only a `.tftest.hcl` file changes. `eng-aws` has 45.
- Not read: `.tf.json`, `.markdown`, and `.MD` files, and `.tfvars` files with another name. The two
  branches have none.
- `github.schema.json` of finops has no hook, because no file that uses it is in Git.

#### Dockerfile Rules Proposed

Line L2, 2026-12-31. Proposal only: the user has not accepted it. Tried on copies of `dx` (9 files,
2 of them templates) and `interop-be-monorepo` (94 files). A review with a second model removed the
rules that also stop correct code. The coordinator repeated the main checks.

| Tool | Where | Blocks | Reports |
| --- | --- | --- | --- |
| hadolint 2.19.0, with ShellCheck inside. No Docker needed | Pre-commit and CI | 22 rules and the ShellCheck group. The most useful are `DL4006`, a pipe that hides a failed download, and `DL3006`, an image without a tag | 23 rules that can be right or wrong, such as `DL3002`, root user, and the size rules (D20) |
| Checkov 3.4.20, already chosen for Terraform | CI | 16 checks: certificate or signature verification turned off, and a password in a layer | Digest, `USER`, and port 22 |

- **Proof:** 51 pairs of a wrong and a right file: 100 of 102 files give the expected result. The
  other 2 are known limits. Checkov: 22 failures on the wrong files, 0 on the right ones.
- **Findings today:** 8 in `dx`, 0 in `interop-be-monorepo`. Two are real. The other 6 need 5
  exception lines.
- **No tool proves the user of the final image from the source.** Check the image after the build.
- **No tool proves every digest from the source.** Two small Checkov policies help, but they miss
  some images and refuse some valid pins, so they only report. Docker has experimental build policies
  that can do this: not tried.
- **Checkov can stop reading in the middle of a file.** After `RUN <<EOF_BUILD` it ignores the
  rest and passes. It also passes when a policy folder is missing. No current file has this form.
- **Still for the reviewer:** `.dockerignore`, `npx package@latest`, and digests in Compose.

#### Python And Bash Rules Proposed

Proposed on 2026-12-31, not accepted. This completes D26: every rule of the official lists of
Ruff 0.15.11, pytest 9.0.3, and ShellCheck 0.12.0, of our skills, and of the PEP 8 and Google
guides has a verifier or a reason to reject it. Findings are in the order this repository, finops,
`eng-aws`.

| Decision | Rules | Findings |
| --- | --- | --- |
| Block, Ruff: 65 new exact codes | 26 `PLE`; `B002`, `B003`, `B008`, `B016`, `B021`, `B022`, `B029`, `B032`, `B035`, `B039`; `RUF006`, `RUF008`, `RUF009`, `RUF016`, `RUF024`, `RUF026`, `RUF030`, `RUF049`, `RUF053`; `PLW0128`, `PLW0177`, `PLW0245`, `PLW1501`, `PLW1507`, `PLW2101`; `S323`, `S501` to `S504`, `S507`; `PGH005`, `PT010`, `PT025`; `EXE004`, `EXE005`, `G101`, `T100`, `UP005` | 0 / 0 / 0 |
| Block, ast-grep: `urlopen` without a timeout | Ruff `S113` does not see `urllib` | 0 / 2 / 2, all real |
| Block, ast-grep: `curl` or `wget` with a direct pipe to a shell | ShellCheck does not find it | 0 / 0 / 0 |
| Block, pytest: a test that returns a value | `error::pytest.PytestReturnNotNoneWarning` | 0 / 0 / 0 |
| Block, ShellCheck `deprecate-which` | finops and `eng-aws` already use it | 0 / 0 / 0 |
| Report | 62 codes that also find correct code, and `ARG001`, `PLW2901`, `TRY301`, `RET502`, `RET503`, `SIM115`, `RUF043` | Many. Most opened results are correct code |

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

### What Each Other Language Needs

Counted on 2026-12-31 on the 19 repositories in the same folder, without vendor files and skills.
The user wants these languages in the first version of the skill too.

| Language | Code to try the rules on | What is missing |
| --- | --- | --- |
| GitHub Actions | 236 files in 19 repositories | Applied in the [trial branches](#applied-in-eng-aws-and-finops) (D38). CI |
| Terraform | 1,100 files in 15 repositories | Applied in the [trial branches](#applied-in-eng-aws-and-finops) (D39). CI |
| Markdown | 1,165 files in 19 repositories | Applied in the [trial branches](#applied-in-eng-aws-and-finops) (D42). CI. markdownlint-cli2 runs only in this repository, and no pre-commit hook here calls it |
| JSON | 1,035 files in 18 repositories | Applied in the [trial branches](#applied-in-eng-aws-and-finops) (D42). CI. Here pre-commit has `check-json`, which also stops duplicate keys |
| YAML | 1,072 files in 19 repositories, workflows included | Applied in the [trial branches](#applied-in-eng-aws-and-finops) (D42). CI. Here pre-commit has `check-yaml`, which also stops duplicate keys. yamllint has a configuration only in `internal-yaml` |
| Dockerfile | None in the 19. Other local clones have some, such as `dx` and `interop-be-monorepo` | [Selection proposed](#dockerfile-rules-proposed), not accepted |
| Java and Spring | None in the 19. Local clones: `idpay-payment` with Maven, `rtp-sender` and `p4pa-auth` with Gradle | The selection and the trial |
| Go | None in the 19. Local clone: `dx`, with 25 files | The selection and the trial |
| Bun | None found, also with a search for `bun.lock` in the organization | Real code. Until then, only small examples |

### What Remains For The Product

| Check | Why no tool covers it | Evidence |
| --- | --- | --- |
| Each tool read every file that it must read | Each tool knows only its own list | Pyright read 10 of 69 files without a warning, because it skips hidden folders |
| Executable script without any `set` line | No ShellCheck rule. A checker with `set -u` is valid | 0 here. 1 real in `eng-aws` |
| Suppression without a reason | ShellCheck recommends a reason but does not enforce it. For Python, `noqaexplain` exists, but it has one star and its own format | About 80 comments here |

The Node.js selection adds the first and third checks for Oxlint, `tsc`, and
dependency-cruiser. It adds one check when a Bun project exists: `bun.lock` must be in Git.

The comparison of old and new errors (D7) is not needed here now: 19 findings can be corrected.

The prototype for strict mode also fails on real code. It reports 11 of 12 scripts, and 7 of
them use the stronger `set -Eeuo pipefail`. Test each check on real code, not only on examples.

### Real Defects Found

The first one is corrected in this repository, and the December CSV in a separate worktree.

| Where | Defect | Proof |
| --- | --- | --- |
| `import-manifest-runner.sh:959`, in `internal-terraform-import` | A live import can end with success without its receipt, because `if` turns off `set -e` | Corrected on 2026-12-31. A new test runs the full import: success without a receipt before, failure after |
| `eng-aws`, `src/scripts/set-cross-admin-role.sh` | If `create-role` fails, the script still attaches `AdministratorAccess` | Read, not run |
| `eng-aws`, `src/scripts/remove-legacy-authorization-states.sh:70` | An AWS failure can look like an empty or partial list, in a script that deletes state | Read. The crash on an empty list was reproduced with Bash 3.2 |
| `eng-aws`, 4 scripts with `SC2337` | An existing AWS profile can be reported as missing | 9 wrong answers in 10 runs, with 60 fake profiles |
| `finops`, `sync.ts:157` and `:761` | A `gh` or npm process has no time limit | A fake `gh` that sleeps was still running after 45 seconds. Line 761 only read |
| `finops`, `resources/exports.json` | The December CSV is not in the list. [Corrected](#corrections-in-the-anti-slop-fixes-worktrees), without a commit | `npm run check` and one test fail |
| `finops`, `aggregate.ts:285` and `:287` | `new Map()` becomes `any` and hides wrong data | With typed maps, `tsc` reports 2 errors |
| `finops`, `detect_cost_anomalies.yml` | A leftover copy. The job really runs in `eng-finops`. Removal in `pagopa/cloud-strategy-finops#12`, together with `README copy.md` | All 91 daily runs failed. `.python-version` and the folder `azure/anomaly_detection` are not on `main`. In `eng-finops` the last 100 runs passed |
| `finops`, `aws-cost-report.yml` | It uses files that are not on `main`, such as `aws/requirements.txt` | Read. It has no runs |
| `finops`, `package.json` | `test:ui` and `test:a11y` point to a missing `e2e` folder | "No tests found" |
| 7 public repositories, `pr-title` workflow, this one included | The title check no longer starts. Since 2026-12-02 GitHub blocks `pull_request_target` by default in affected public repositories | The latest runs end with `startup_failure` in the 4 repositories with runs after that date. The run page names the cause. Corrected in `_pr-title.yml` of this repository with the `pull_request` trigger, without a commit |
| `eng-gcp-authorization`, `eng-github-authorization`, `eng-github-authorization-v2` | Workflow inputs run as shell code | 12 zizmor `template-injection` findings with high confidence |
| `finops`, `io_costs.py:42` and `:79`; `eng-aws`, `publish_message.py:245` and `github_api.py:343` | `urlopen` has no time limit: the program can wait forever | ast-grep, and read |
| `dx`, `verifier-Dockerfile:16` and `environment.Dockerfile.tmpl:30` in `harbor-bench` | A download goes directly to a shell. If it fails, the build continues | hadolint `DL4006` |
| `rtp-sender`, `SepaRequestToPayMapper.java:365` | The server time gets the label Europe/Rome. On a UTC server the SEPA time is wrong by 1 or 2 hours. Other classes there use the Rome zone correctly | Read, and found by Error Prone. No time zone was found in the image. The platform settings were not checked |
| `eng-aws-governance`, `src/ta-dashboard/main.tf:322` and `:397` | The Lambda runtime `nodejs20.x` is retired | TFLint |
| `eng-aws-governance`, `src/observability/50-cloud-trail.tf:97` | CloudTrail without log file validation | Checkov `CKV_AWS_36` |

### Corrections In The anti-slop-fixes Worktrees

Accepted by the user, without a commit. Each correction was red before and green after. The
coordinator repeated the main checks. Two judges reviewed each repository.

| Repository | Correction | Result |
| --- | --- | --- |
| `finops` | 4 type errors in `check.test.ts` | `tsc` reads 37 of 37 files, 0 errors, in a copy with the trial configuration |
| `finops` | December CSV added to `resources/exports.json` and to the same list in `months.test.ts` | `check` and the build pass. 101 of 101 tests pass |
| `finops` | `src/theme.ts` no longer imports the type from the mock | dependency-cruiser: 0 errors, 42 modules read. The built page is identical |
| `finops` | Quotes around the 13 account IDs | yamllint: from 13 to 0. PyYAML gives the same values, and Terraform keeps the zeros |
| `eng-aws` | The Python code shared by the actions is now in four packages: `ci_validation`, `terraform_scope`, `cross_vertical`, and `pr_checks`. Each action sets `PYTHONPATH`. No script changes `sys.path` | 1,300 tests pass, 1,284 before. import-linter can read the packages |
| `eng-aws` | Quotes around the 13 account IDs, and in the generator `tools/meta_platforms_creator` | yamllint: from 13 to 0. PyYAML gives the same document |
| `finops` | 28 Oxlint findings, from `any` maps to tests without a message | Oxlint: from 28 to 0, with two written exceptions. `tsc` now sees wrong data |
| `finops` | `gh` and npm stop after 120 seconds. A forced stop also ends the child processes, and a late result is a failure | A fake command that ignores the first signal is now refused. 120 seconds is a proposal for the owner |
| `finops` | `months.test.ts` reads the CSV list from `exports.json`, an unknown `perimeterColor` key fails in `tsc`, and the reload test fails without the watcher | 104 of 104 tests pass |
| `eng-aws` | The generator writes the same structure and values as `platforms.yaml` | 36 generator tests pass. With 124 declared accounts, the text is identical |
| `eng-aws` | Two accounts keep their platform by a written rule, because their tag is missing or `unknown` | The first version moved one account to `unknown`. A judge found it |

- **The next regeneration removes the quotes in finops,** until the correction of the generator in
  `eng-aws` is merged.
- **Before the merge, run the generator once with `--stdout` and a read-only profile.** No run on
  the real AWS accounts was made.
- **Move the declaration of the account in the `unknown` folder to its platform.** Terraform writes the tag `unknown` today,
  and it overwrites a tag added by hand.
- **16 Python files of the `eng-aws` actions need `PYTHONPATH` when started directly.** All known
  callers set it.
- **Seven `eng-aws` tests need PyYAML and Pytest in the first `python3` on `PATH`.** They pass with
  Bash 3.2. The earlier note that they need Bash 4 was wrong.
- **A slow check in `finops` can now fail after the snapshot is published.** The operator keeps the
  snapshot, runs `npm run check` alone, and does not sync that date again. Ctrl-C does not stop the
  check, which ends alone.
- **Older defects, not corrected.** In `finops`, the dark mode has text that is almost unreadable,
  and one test in `aggregate.test.ts` takes up to 4.6 seconds of its 5.
- **`eng-aws-governance` and `eng-finops` have the same 13 IDs without quotes.** They are not in
  the accepted corrections.
- **Not proven:** CI in both repositories, the live AWS tags, and the other pages of the dashboard.

## Trial Results

Measured on 2026-12-31. The user asked for a dedicated branch in the other repositories.
Both branches are named `anti-slop-checks`, in a separate worktree. They have
configuration and development
dependencies only, and no code change. The user committed and pushed both branches on
2026-12-31: finops `dbd3ea3`, `eng-aws` `8b74039`. They have no pull request and no CI run.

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

Checked again on 2026-12-31, after the commits, on temporary copies. The Ruff totals, the
dependency-cruiser result, and the prototype cases are the same. The new findings are:

- **ast-grep skips hidden folders by default.** In `eng-aws` it reports 9 results. With
  `--no-ignore hidden` it reports 99, because it also reads `.github/`. This is the third
  false pass.
- **A new context passes in `eng-aws`.** With a new folder `tools/new_area`, `.importlinter`
  exits with 0, so D23 is not applied there. On a copy, a `layers` contract with
  `exhaustive = True` passed on the current code and failed on the new folder.
- **The finops npm hooks cannot run in the current CI.** The pre-commit job runs in the image
  `pre-commit-terraform` v1.105.0. Its Dockerfile does not install Node.js. This comes from
  the Dockerfile, not from a CI run.
- **The hooks do not use D7 yet.** They fail on every old error, and CI runs them on all
  files. A pull request from these branches would fail.
- **finops has gaps.** Its Python has no declared contexts, and no hook checks the
  TypeScript in `local-copilot-credits-sync`.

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

## Rules Ready To Leave The Skills

None on 2027-01-01. D16 asks for three things, and the third is false for every language: the
control does not run yet in each repository that uses it. The tables above have 122 rules in
7 languages:

| Language | Rules | Candidates, marked Tool | Why they stay today |
| --- | --- | --- | --- |
| Python | 31 | 7 | The rules are chosen, but are not installed in the repositories |
| Bash | 23 | 10 | The same. The POSIX rule also needs the declared dialect: today the runner forces Bash |
| Node.js and TypeScript | 20 | 9 | They run only in the finops and `eng-aws` branches, not merged |
| Bun | 7 | 2 | Used only in finops. First merge the branch |
| Terraform | 18 | 8 | Three of them are off by default. The blocking list waits for the setup skill |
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
  `noqa` to each old error breaks that rule. D7 adds no mark. See
  [existing violations](#existing-violations).
- **Checkers inside skills.** `internal-bash`, `internal-json`, `internal-makefile`,
  `internal-markdown`, and `internal-yaml` contain their own checker. Some also contain
  their own rules. With D19, these rules move to the repository configuration.
- **Shared pre-commit file.** Solved by D40: `local-sync-repos` no longer copies it, and the setup
  skill will own it.

- **Order of the arguments in a Terraform variable.** Decided (D21): `type`, then
  `description`, as in `internal-tf`. The imported Terraform skill asks for the opposite.
  In `eng-aws`, 59 variables follow the decided order and 29 do not.
- **Limits on size and complexity.** Decided (D20): report them, do not block. A fixed
  limit blocks code that nobody proved wrong. With the default limits, Ruff reports 59
  errors here, 51 in finops, and 138 in `eng-aws`.
- **Coverage threshold.** The skills say that line coverage is not the goal. Use it as a
  signal, not as a gate.

## Evidence

Read on 2026-12-31. The main agent read the internal skills of each language with their
references. It only searched, and did not fully read, `internal-terraform-import`, the
Bash references about tests, output, and templates, and the imported Go and Terraform
skills. Ruff rules were looked up in version 0.15.11. Other rule names were found in the
official source. ShellCheck, TFLint, Oxlint, Bun, import-linter 2.18,
dependency-cruiser 18.9.1, and ast-grep 0.51.4 were run. PMD, SpotBugs, ArchUnit,
golangci-lint, pyright, and the CI tools were not run. The hooks were run with pre-commit on
temporary copies of the two branches. gpt-6.3-astra
compared the tables with the skills. The main agent checked its findings in the files and
added them.

A clean Claude Opus 5.6 agent searched the best rules in public sources only. See its
[report](../../sources/2026-12-31-best-rules-research.md). It ran nothing. It found no study that proves that structure rules
reduce the errors of agents. gpt-6.3-astra then challenged the proposal for our own tool
and did not repeat the measures.
