---
name: internal-python-script
description: Use when creating or changing directly executed Python, such as standalone scripts and CLIs, automation or CI entrypoints, standalone data jobs, small operator toolkits, or their tests. Route package code and its CLI adapters to /internal-python-project, and mixed or unclear ownership to /internal-python.
---

# Python Script Skill

Produce a directly executed Python tool, a change to one, or its tests, so that
the result satisfies every rule below.

## When to use

This skill owns Python work whose primary contract is direct execution:

- new or changed standalone scripts, CLIs, automation, or data-processing
  entrypoints;
- small multi-entrypoint toolkits with tests or several maintained files,
  including a `lib/` imported only by the toolkit's own entrypoints.

This skill applies the complete script baseline itself.

## When not to use

- If the work is reusable imported behavior in a package, library, application,
  service, or framework-owned flow, route it to `/internal-python-project`. The
  same applies to:
  - a thin CLI adapter over package code;
  - a `lib/` imported outside the toolkit or published as a package.
- If the change touches both kinds of importer, or its contract is still
  unresolved, route it to `/internal-python`.

For new files, decide from packaging metadata or the consumer named in the
request.

When you route work away, name the owner skill in the answer. State the deciding
evidence: each known importer, and the packaging metadata if there is any. Do not
apply the rules below to that work. If the owner skill is not available, say so.
If you still give a draft, say that the owner's rules were not checked.

## Workflow

Contract first, then code, then observed results.

1. **Confirm the contract.** Identify the entrypoints, arguments, exit codes,
   outputs, and runner that operators or automation depend on. **Complete
   when:** the execution contract and its consumers are named.
2. **Apply the script contract.** Follow the rules in the sections below and the
   repository's existing layout.
   - Before you write any code or test, or change dependencies, read the mistake
     table in `references/common-mistakes.md`.
   - If you need guidance on a repository-aligned layout, an importable
     entrypoint, hash-locked requirements, or a launcher, read
     `references/layout-and-templates.md` first.
   - If the tool's contract includes human lifecycle output, bounded
     diagnostics, redaction, or final summaries, read `references/reporting.md`
     first.

   **Complete when:** each changed entrypoint and helper satisfies every contract
   rule, applying repository conventions only where a rule defers to them.
3. **Validate.** Follow [Write the tests](#write-the-tests) and
   [Run the checks](#run-the-checks). **Complete when:** each check has an
   observed result or a named evidence gap.

## Script contract

### Layout and entrypoints

- Follow the repository's existing layout, runner, test naming, and validation
  commands before adding structure.
- Keep entrypoints thin and importable. Parse arguments, resolve paths,
  orchestrate helpers, and return an exit code through `main() -> int` plus
  `raise SystemExit(main())`.
- Keep argument parsing and script-owned configuration at the entrypoint
  boundary. No fixed physical section is prescribed.
- Pass helpers explicit parameters or a small typed settings object.
- Add a dedicated tool folder or toolkit root only when a standalone tool owns
  dependencies, assets, configuration, or multiple maintained files.
- If the repository's existing toolkit layout supports it, put shared helpers
  under `lib/`.
- Use `argparse`, `pathlib`, type hints, and `asyncio` only when the tool's
  inputs, boundaries, or I/O workload justify them.
- Add `run.sh` only when external packages need a launcher and no existing
  repository runner owns the setup.
- Keep setup or dependency installation out of ordinary execution unless the
  declared runner explicitly owns bootstrap.

### Reproducible results

- If time, configuration, or external data affects a decision, resolve it at its
  boundary.
- If output stability matters, name the observable output and define how
  equivalent inputs and ordering ties are handled. Test tied items in two input
  orders, with a fixed date or time if the output depends on one.
- For persistent effects, define the expected state after failures and retries.
  Test the failure and the retry in one case that starts from a state saved by an
  earlier run, not from an empty one.

### Human and machine output

- Keep human-facing rendering out of reusable helpers.
- Use `rich` only when polished human terminal output is part of the accepted
  contract.
- Keep JSON and other machine-readable output plain. Add a format only when a
  real automation consumer needs it.

## Compact Python baseline

- Prefer explicit control flow, clear names, small helpers, and
  repository-declared runtime selection.
- Keep comments, docstrings, logs, exceptions, and CLI output in English.

## Dependency policy

- Preserve the repository-declared dependency manager. Do not vendor libraries or
  fallback dependency mirrors.
- For pip requirements, keep exact pins and hashes in the owning requirements
  file. Generate the lock output with
  `pip-compile --generate-hashes` and validate it with
  `pip install --require-hashes -r requirements.txt`.
- If another manager is declared, update its canonical lock artifact and use its
  frozen or locked validation command.
- When you choose between stdlib and an external library, record a short decision
  note in the pull request or commit description that introduces the dependency.
  If you only provide the text of the note, say where it goes.
  If several entrypoints use the same dependency set, record it once per shared
  toolkit lock.

## Testing and validation

### Write the tests

- If you author or reorganize tests, read
  [Testing recipes](references/testing.md) first.
- If the repository declares a test framework, preserve it. If it declares none,
  prefer pytest for a new suite.
- Test real helper decisions in process. Retain focused process tests for the
  public CLI, exit codes, diagnostics, and file effects.
- Name the defect that each test detects.
- Before you add a test, check existing coverage of that defect at the relevant
  boundary. If the gap is another case of the same rule, extend the existing case
  table.
- Use independent expected results and meaningful success, error, and boundary
  cases.
- Isolate mutable state. Mock only true external boundaries.
- For execution contracts, execute the documented invocation. Give subprocess
  tests explicit arguments, workspace, environment, and a bounded timeout.

### Run the checks

- Run focused tests first, then relevant integration and declared compatibility
  checks.
- Use the declared interpreter or shared runner for focused tests and syntax
  checks. Run `py_compile` or `compileall` only over changed source paths.
- Run the declared linter on changed files. Remove unused imports that it
  reports. Do not suppress them with `noqa` or broader exclusions.
- Measure comparable timings before you claim gains.
