---
status: accepted
---

# Setup Skill

This document describes the skill that installs the controls of the
[anti-slop stack](../../guides/anti-slop-stack.md). The skill exists only as a draft. The
[Creator plan](creator-plan.md) says how to build it, and it wins if the two documents differ. The
[roadmap](spec.md#decisions) owns the decisions. The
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
- Every blocking error makes the check red, old errors too. The first version does not compare with
  the base branch (updated on 2027-01-02). The setup lists the old errors before the user decides.
- A failure message states the violation and how to correct it.
- In Terraform repositories, `terraform plan` and `terraform apply` stay the
  workflow entry points. The verify command does not wrap them.

## How The Skill Chooses The Controls

The user decided on 2026-12-31 (D35) that the skill analyzes the code and separates what every
repository gets from what is specific to one repository.

| Group | Chosen from | Example |
| --- | --- | --- |
| Always | Nothing. Every repository gets it | Secrets, text hygiene, the two checks of our own |
| By language | The files in Git | Ruff if the repository has Python |
| Specific | The structure and the real findings of the code | Contexts, vendor folders, justified exceptions, minimum versions |

The specific part stays in the native configuration of each tool (D19, D23).

The first two groups need no approval. The skill proposes each specific control with its
evidence and waits for a yes (D37).

## Pre-commit And CI

The [Creator plan](creator-plan.md#one-workflow-per-repository) updates D37. Each repository gets one
independent `ai-factory.yml`, with one job for each group and the final job `AI Factory Gate`.
Terraform validation stays out of the commit. Each check belongs to one group. The old CI stays, and the
user removes it later.

## First Local Pilot

The first pilot ran on a copy of this repository on 2027-01-02, with an earlier version of the draft.
It proved that `audit` is read-only, that a second `apply` changes nothing, and that a skipped file is
found. It called `validate-code.sh`. The new command does not (updated on 2027-01-02).

Repeat the trial on a copy of this repository with the new command, then follow the
[acceptance criteria](creator-plan.md#acceptance-criteria).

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
3. The fast hooks and the slow groups.
4. The suppression of the tool for a false alarm, with a written reason.
5. One bad case and one valid case for each control.
6. The families that do not apply, with the reason.

The table names the accepted tools. The [rules document](rules-to-config.md) has the rules, the
versions, and the limits. If the repository already has a tool that does the same work, keep it.

| Stack | Blocks | Only reports |
| --- | --- | --- |
| Python | Ruff, ast-grep, pytest in strict mode, import-linter if the repository has contexts | The weaker Ruff codes, size and complexity |
| Node.js and TypeScript | Oxlint, `tsc --noEmit`, Vitest, dependency-cruiser if the repository has contexts | knip, size and complexity |
| Bash | ShellCheck, ast-grep, with the tests in pytest | `SC2310`, `SC2311`, `SC2312` |
| Terraform | `terraform fmt`, `terraform validate`, TFLint, 19 Checkov rules | The other Checkov rules |
| GitHub Actions | actionlint, zizmor, check-jsonschema | The weaker zizmor results |
| Dockerfile | hadolint, 16 Checkov checks | The report list, without the rejected rules |
| Java and Spring, not proven | `javac`, Error Prone, PMD, Find Security Bugs, ArchUnit, JUnit | See the rules document |
| Go, not proven | golangci-lint, `go mod tidy`, go-arch-lint, `go test` | See the rules document |
| Markdown, JSON, YAML | markdownlint, lychee, pre-commit hooks, yamllint, own schemas | Four Markdown rules |
| Bun | Deferred | Deferred |

Dockerfile and GitHub Actions have one recipe each. Markdown, JSON, and YAML each have their own
recipe (D41).

## Verify Command

Each repository has one verify command with the same name in all repositories.
It calls the native tools of each stack. Rules stay in native tool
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
| Existing violations | The list. They are red until someone corrects them |
| Blocking | Yes or no, and since when |
| Skill claim | The exact words that the control can replace, or `none` |
| What stays in the skill | The judgment part, or `nothing` |
| Coverage | Repositories that use the language, and which ones have the control |

## Conflicts To Resolve

- **Bash tests.** Solved by D13. The tests are in Python, without Bats.
- **Pre-commit file.** Solved by D40. This skill owns the file, and `local-sync-repos` no longer
  copies it. Until this skill exists, nobody updates the file in the other repositories.
- **Recipe coverage.** Still open, and out of the first version. The recipes cover types, lint, boundaries, dead code, and
  tests. They do not yet cover property, snapshot, and mutation tests, reproducible
  builds, or proof in the running product.
