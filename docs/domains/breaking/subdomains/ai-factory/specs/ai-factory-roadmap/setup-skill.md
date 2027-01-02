---
status: proposed
---

# Setup Skill

This document describes the skill that installs the controls of the
[anti-slop stack](../../guides/anti-slop-stack.md). The skill exists as a draft and has a local
pilot. The [roadmap](spec.md#decisions) owns the decisions. D11 to D17 are accepted. D18 puts
check configuration before the skill that installs it. D31 adds the Python product that the
skill copies into each repository. The
[accepted requirements](spec.md#requirements) apply.

## What The User Asked For

One skill prepares the environment, both global and for each repository: pre-commit,
other tools, and the rules and policies of each language that the user names.

## Modes

The name is `internal-ai-factory-creator` (D36). The skill does only the setup (D37). It
selects, installs, and proves the tools. The tools, pre-commit, and CI do the checks, and they
run without the skill and without an agent.

| Mode | Result |
| --- | --- |
| `audit` | Read-only gap report by family, with the current tool or `missing` |
| `apply` | Tool configuration, pre-commit triggers, one verify command, and the parallel CI |
| `prove` | For each control, one bad case that fails and one valid case that passes |

- A script performs detection, installation, and proof. The skill keeps only
  the choices that need judgment.
- The skill is generic. Its core does not name a technology. Each recipe
  follows the [stack recipe contract](#stack-recipes).
- A new control on old code uses a ratchet. It compares single occurrences, not
  totals, and blocks only new ones.
- A failure message states the violation and how to correct it.
- In Terraform repositories, `terraform plan` and `terraform apply` stay the
  workflow entry points. The verify command does not wrap them.

## How The Skill Chooses The Controls

The user decided on 2026-12-31 (D35) that the skill analyzes the code and separates what every
repository gets from what is specific to one repository.

| Group | Chosen from | Example |
| --- | --- | --- |
| Always | Nothing. Every repository gets it | Secrets, GitHub Actions, the check that each tool read every file |
| By language | The files in Git | Ruff if the repository has Python |
| Specific | The structure and the real findings of the code | Contexts, vendor folders, justified exceptions, minimum versions |

The specific part stays in the native configuration of each tool (D19, D23).

The first two groups need no approval. The skill proposes each specific control with its
evidence and waits for a yes (D37).

## Pre-commit And CI

The [confirmed Creator plan](creator-plan.md) updates D37. Install one independent
`ai-factory.yml` per repository. Run pre-commit on all files alongside Terraform
validation and other applicable jobs. Keep Terraform validation out of ordinary
commits. Give each check one owner and let independent jobs finish after a failure.
`AI Factory Gate` reports failures and unexpected skips. Leave legacy CI in place
for the user to retire.

## First Local Pilot

Continue on a copy of this repository with Python and Bash. The historical pilot
delegated to `validate-code.sh`. The target wrapper `./verify-ai-factory.sh` calls
the Python project. Prove [both modes and individual groups](creator-plan.md#local-verification)
before extending the pilot. Preserve existing hooks while resolving coverage gaps.

Keep one implementation of the D7 comparison for the active recipes. Test it with real tool
output. The pilot must accept an old finding, reject a new one, and name a file that a check
skips. Use native file lists when they establish coverage. Use controlled invalid inputs in
`prove` when a native list is unavailable. The second `apply` must leave the same files.
An open recommendation appears in `audit` and waits for approval before `apply` enables it.

The first release still requires all recipes in D37 and D41. Required checks on `main` depend
on the GitHub trials for D4.

## Coverage By Family

Accepted in D13 and D14: assess each family, then install a piece or record why
it does not apply.

| Family | What the setup skill does |
| --- | --- |
| [1. Codebase shape](../../guides/anti-slop/1-codebase-shape.md) | Reports. Refactoring is normal work |
| [2. Static analysis](../../guides/anti-slop/2-static-analysis.md) | Installs and proves |
| [3. Testing](../../guides/anti-slop/3-testing.md) | Installs the runner and the templates. The tests need knowledge of the product |
| [4. Formal methods](../../guides/anti-slop/4-formal-methods.md) | Reports a risk that can justify them |
| [5. Runtime](../../guides/anti-slop/5-runtime.md) | Reports what is missing |
| [6. Feedback loop](../../guides/anti-slop/6-feedback-loop.md) | Installs and proves |
| [7. Agent judgment](../../guides/anti-slop/7-agent-judgment.md) | Changes no skill |

## Global And Local Part

Accepted in D17:

| Part | Contains | Does not contain |
| --- | --- | --- |
| Global, on the computer | The tools, such as pre-commit and the language runtimes | Rules and policies |
| Local, in each repository | Rules, versions, hooks, the verify command, and the CI job | Anything that works on one computer only |

CI repeats the local checks, so they also apply to a person who did not run the setup.
The sources have no recipe for the global part. It is our own design.

## Stack Recipes

The core detects every stack in the repository and combines the matching
recipes. Each recipe supplies the same six parts:

1. Detection, from manifests and lockfiles.
2. The tool for each control, by family.
3. The fast and the full command.
4. The ratchet method for existing violations.
5. One bad case and one valid case for each control.
6. The families that do not apply, with the reason.

The table lists default candidates. Confirm current versions and support in the
official documentation when each recipe is written. If the repository already
has a working tool for a control, keep it. Use the default only to fill a gap.

| Stack | Types | Lint and format | Boundaries and dead code | Tests | Native entry |
| --- | --- | --- | --- | --- | --- |
| Python | pyright | Ruff | import-linter, vulture | pytest | Project environment |
| Node.js | `tsc --noEmit` | ESLint or Biome | dependency-cruiser, knip | Existing runner | Package manager from the lockfile |
| Bun | `tsc --noEmit` | ESLint or Biome | dependency-cruiser, knip | `bun test` | `bun run` |
| Bash | Does not apply | ShellCheck, shfmt | Does not apply | In conflict, see [below](#conflicts-to-resolve) | Script files |
| Java | Compiler with warnings as errors, Error Prone | Spotless | ArchUnit | JUnit | Maven `verify` or Gradle `check` |
| Terraform | `terraform validate` | `terraform fmt`, TFLint, Checkov for security | Does not apply | `terraform test` | Terraform CLI |

Workflow files and Dockerfiles use one shared recipe, because they occur in every stack.
Markdown, JSON, and YAML each have their own suite (D41). For workflow files, the candidates are actionlint, zizmor, and check-jsonschema.

## Verify Command

Each repository has one verify command with the same name in all repositories.
It only calls the native entry of each stack. Rules stay in native tool
configuration, so editors and existing builds use them too. The agent, the
user, and CI run the same command. It has a fast scope for the inner loop and a
full scope for "done". A skipped tool is a failure, not a silent pass.

A pre-commit hook gives an earlier answer on the same rules. It does not replace CI,
because each person must install it.

## Control Record

Fill in one record for each control. It connects the setup skill to the
[plan for the skills](skills-split.md).

| Field | Content |
| --- | --- |
| Failure | One real example of the error |
| Card and piece | Where it is in the stack |
| Repository and language | Where the control runs |
| Tool and configuration | Name, version, and file |
| Owner | Who maintains the rule |
| Prerequisites | What must exist first |
| Bad case | Input, expected failure, and observed result |
| Valid case | Input, expected pass, and observed result |
| Existing violations | The list, and what happens to them |
| Blocking | Yes or no, and since when |
| Skill claim | The exact words that the control can replace, or `none` |
| What stays in the skill | The judgment part, or `nothing` |
| Coverage | Repositories that use the language, and which ones have the control |

## Conflicts To Resolve

- **Bash tests.** An earlier draft of the Bash recipe proposed Bats. `internal-bash`
  and `internal-bash-script` forbid it and ask for tests in Python that run the script.
  Recommendation: follow the skills, so the Bash recipe needs pytest.
- **Pre-commit file.** Solved by D40. This skill owns the file, and `local-sync-repos` no longer
  copies it. Until this skill exists, nobody updates the file in the other repositories.
- **Recipe coverage.** The recipes cover types, lint, boundaries, dead code, and
  tests. They do not yet cover property, snapshot, and mutation tests, reproducible
  builds, or proof in the running product.

## Later Questions

D18 answers where to start: static analysis, then verification in CI. Still open:

1. What blocks a merge (D4)?
2. How do we resolve the conflicts above?
