# 2. Static Analysis

**Slop it stops.** Known errors that a person finds again in each review.

**Question.** Can a tool decide this from the text of the code, before anything runs?

## Pieces

| Piece | Use it when | Must fail | Must pass | Here |
| --- | --- | --- | --- | --- |
| Type checker | The language has types or annotations | A call with the wrong type | The correct call | Tried on Python: 3 errors. Not configured |
| Standard lint | The language has a linter | One known error for each rule set | Normal code | Present: Ruff with a small rule set, ShellCheck, TFLint, actionlint, zizmor |
| Custom lint rule | The same error came back | The error that came back | The legitimate use closest to it | Validators exist for skills and the catalog. No rule for code patterns found |
| Formatter | The language has a formatter | A file with another format | A formatted file | Present: Ruff, shfmt, `terraform fmt` |
| Import and dependency rules | The code has areas with a boundary | An import of an internal file | An import of the public entry | Not found |
| Dead code and unused exports | The language has a reliable tool | An unused function | An entry point that another program calls | Tried on Python: no findings. Not configured |

A result about dead code is a candidate. Check external entry points and dynamic use
before you delete.

## Make A Control Blocking

1. The message says what is wrong and how to correct it.
2. The valid case passes. If legitimate code fails, narrow the rule first.
3. If old violations exist, compare single occurrences, not totals. Yesterday A and B,
   today B and C: the total is still two, but C is new and must fail.

## Tool Or Skill

These are real rules from our skills. The tool is a candidate. Confirm that the
installed version supports the rule before you use it.

| Rule in a skill today | Candidate tool | What stays in the skill |
| --- | --- | --- |
| `internal-bash`: "Quote expansions." | ShellCheck | Exceptions where splitting is intended |
| `internal-github-actions`: pin actions to a full SHA | zizmor | Nothing |
| `internal-docker`: pin images by digest, run as a non-root user | A Dockerfile linter or a policy check | Which base image to choose |
| `internal-nodejs`: "If `any` is unavoidable, justify it." | TypeScript lint blocks `any` without a justification | Whether the justification is good |
| `internal-python`: "Prefer type hints on public or non-trivial code." | Ruff or the type checker | Which private code is "non-trivial" |

## Setup Skill

Proposal, decision D14: it installs, configures, and proves this family. The
[recipes](../../specs/ai-factory-roadmap/setup-skill.md#stack-recipes) name the tools
for each language.

## Source And Open Points

- Source: sections 4.3, 5.3, and 7.2.
- Open: old violations (D7) and required checks (D4).
