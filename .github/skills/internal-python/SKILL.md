---
name: internal-python
description: Use when Python work has no single primary contract, such as shared modules changed together with independently executed scripts, cross-cutting typing, dependency, test, or runtime concerns, or unclear ownership. Route package code to /internal-python-project, standalone scripts to /internal-python-script, and diff or PR reviews to /internal-review-code.
---

# Internal Python

Produce a checked Python change or evidence-based review findings for work that
has no single primary contract, or hand work with one clear contract to its owner.

## When to use

This skill owns Python work without one clear primary contract:

- mixed changes that touch both importable modules and independently executed
  entrypoints; a thin CLI adapter over package code or a toolkit's private
  helpers do not make a change mixed;
- cross-cutting control flow, typing, configuration, runtime, dependency, test,
  or output concerns;
- single-file fixes whose contract cannot be inferred from importers,
  entrypoints, or packaging metadata;
- Python-specific review depth requested by a review owner.

This skill completes mixed and cross-cutting work itself.

## When not to use

- If repository evidence shows that reusable imported behavior is the one primary
  contract, route the work to `/internal-python-project`.
- If repository evidence shows that direct execution is the one primary contract,
  route the work to `/internal-python-script`.
- Route a whole diff, branch, or pull-request review to `/internal-review-code`.

## Workflow

Classify the contract before you route the work or apply a rule.

1. **Classify the primary contract.** Inspect entrypoints, import sites,
   packaging metadata, and tests. Decide from the importers:

   | Evidence | Label |
   | --- | --- |
   | People, cron, or CI run it, and only its own entrypoints or tests import it | direct-execution |
   | Code outside its toolkit imports it, or it is published as a package | imported |
   | The change touches both | mixed |
   | No importer, entrypoint, metadata, or request text shows the contract | unresolved |

   For new files, use packaging metadata or the consumer named in the request. A
   missing `__main__` block does not show a library, and missing importers do not
   show a script.

   State the label and its deciding evidence in the answer. For unresolved, say
   that this skill keeps the change because of what is missing: importers, an
   entrypoint, or packaging metadata. Suggest no other label.
   **Complete when:** the answer names one label, imported, direct-execution,
   mixed, or unresolved, and its deciding or missing evidence.
2. **Route or apply the baseline.**
   - If the contract is clear, load its owner from
     [When not to use](#when-not-to-use) and pass on the classification evidence.
     For that work, the owner's rules replace step 3 and every section after it.
   - If the owner skill is not available, say so. State its name and the deciding
     evidence. If you still give a draft, base it on the request and the
     repository's conventions, not on the sections after step 3. Say that the
     owner's rules were not checked.
   - For the work that this skill owns, including an unresolved change, apply the
     [Cross-cutting baseline](#cross-cutting-baseline) to every changed file. If
     the work includes tests, follow [Testing workflow](#testing-workflow).
   - If a review caller needs Python defect depth, read
     `references/review-anti-patterns.md` for evidence-based findings before you
     report. Leave formatter- and linter-owned diagnostics to the configured
     tooling.

   **Complete when:** each changed file satisfies every baseline rule, or the
   owner skill is loaded and has the classification evidence, or the answer names
   the unavailable owner and that evidence.
3. **Validate.** Run the checks in [Validation](#validation). **Complete when:**
   each check has an observed result or a named evidence gap.

## Cross-cutting baseline

- Prefer explicit control flow, early returns, guard clauses, and clear names.
- Prefer type hints on public or non-trivial code.
- Keep reusable logic explicit about its inputs.
- Put environment-specific and operator-tuned values at a configuration or
  composition boundary. Do not scatter them through implementation code.
- Place each Python test in the native test location of the component that owns
  the behavior, such as a real CLI, subprocess, filesystem, protocol, JSON, or
  wrapper contract.
- Use a shared repository-level test directory only for behavior that crosses
  component boundaries.
- Reading another technology's source or configuration alone does not establish a
  Python test boundary.
- Preserve the repository-declared dependency manager and its canonical lock
  artifact.
- Do not vendor libraries, wheelhouses, copied site-packages, or fallback
  dependency mirrors.
- Keep machine-readable output plain data. Keep human-facing rendering at an
  entrypoint or adapter boundary.
- Keep comments, docstrings, logs, exceptions, and CLI output in English.
- Add focused native coverage for new or changed behavior. For syntax-only
  changes, use the nearest repository-owned syntax or runtime check.

## Testing workflow

- If you author or reorganize tests, read
  [Testing recipes](references/testing.md) first.
- If the repository declares a Python test framework, preserve it. If it declares
  none, prefer pytest for a new suite. Do not migrate a working suite as part of
  an unrelated change.
- Name the changed contract and a representative defect that each new test
  detects.
- Before you add coverage, apply the duplication check from `/internal-tdd`:
  - If an existing check detects the defect, run that check.
  - If a case of the same rule is missing, extend the existing check.
  - If the gap is distinct, add a focused check.
- Derive expected results independently. Cover meaningful success, error, and
  boundary cases.
- Assert observable results and effects, not private layout.
- Keep mutable state isolated. Mock only true external boundaries.
- Test pure decisions in process. Use real CLI or subprocess tests for execution
  contracts.
- Keep component ownership explicit for mixed Python and shell work.
- Run focused native tests first, then relevant integration and declared
  compatibility checks.
- Measure comparable timings before you claim speed gains.

## Validation

- Use the repository wrapper or declared runtime before ambient `python3`.
- For behavior changes, run the nearest focused native test command.
- Keep imports minimal and backed by actual usage while you write Python.
- Before handoff, run the repository's declared static-analysis or lint check
  against every changed `.py` file.
- If the check reports unused or otherwise dead imports, remove the imports. Do
  not suppress them with `noqa` or broaden exclusions.
- Keep compile and test scope narrow. Exclude virtual environments, caches,
  exports, generated outputs, and dependency trees from broad sweeps.
