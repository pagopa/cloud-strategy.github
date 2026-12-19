---
name: internal-python-script
description: Use when creating or changing directly executed Python, such as standalone scripts and CLIs, automation or CI entrypoints, standalone data jobs, small operator toolkits, or their tests. Route package code and its CLI adapters to /internal-python-project, and mixed or unclear ownership to /internal-python.
---

# Python Script Skill

## When to use

This skill owns Python work whose primary contract is direct execution:

- new or changed standalone scripts, CLIs, automation, or data-processing
  entrypoints;
- small multi-entrypoint toolkits with tests or several maintained files,
  including a `lib/` imported only by the toolkit's own entrypoints.

It applies the complete script baseline itself. Route reusable imported
behavior in a package, library, application, service, or framework-owned flow,
including a thin CLI adapter over package code or a `lib/` imported outside
the toolkit or published as a package, to `/internal-python-project`. Route a
change that touches both kinds of importer, or whose contract is still
unresolved, to `/internal-python`. For new files, decide from packaging
metadata or the consumer named in the request.

## Workflow

1. **Confirm the contract.** Identify the entrypoints, arguments, exit codes,
   outputs, and runner that operators or automation depend on. **Complete
   when:** the execution contract and its consumers are named.
2. **Apply the script contract.** Follow the rules below and the repository's
   existing layout. **Complete when:** each changed entrypoint and helper
   satisfies every contract rule, applying repository conventions only where
   a rule defers to them.
3. **Validate.** Run the checks in
   [Testing and validation](#testing-and-validation). **Complete when:** each
   check has an observed result or a named evidence gap.

## Script contract

- Follow the repository's existing layout, runner, test naming, and validation
  commands before adding structure.
- Keep entrypoints thin and importable. Parse arguments, resolve paths,
  orchestrate helpers, and return an exit code through `main() -> int` plus
  `raise SystemExit(main())`.
- Keep argument parsing and script-owned configuration at the entrypoint
  boundary without prescribing a fixed physical section. Helpers accept
  explicit parameters or a small typed settings object. Resolve time,
  configuration, and external data at their boundaries when they affect a
  decision. When output stability matters, name the observable output and
  define how equivalent inputs and ordering ties are handled. For persistent
  effects, define expected state after failures and retries.
- Add a dedicated tool folder or toolkit root only when a standalone tool owns
  dependencies, assets, configuration, or multiple maintained files. Put shared
  helpers under `lib/` when the repository's existing toolkit layout supports it.
- Keep human-facing rendering out of reusable helpers. Use `rich` only when
  polished human terminal output is part of the accepted contract. Keep JSON
  and other machine-readable output plain, and add a format only when a real
  automation consumer needs it.
- Add `run.sh` only when external packages need a launcher and no existing
  repository runner owns the setup. Keep setup or dependency installation out
  of ordinary execution unless the declared runner explicitly owns bootstrap.
- Use `argparse`, `pathlib`, type hints, and `asyncio` only when the tool's
  inputs, boundaries, or I/O workload justify them.

## Compact Python baseline

- Prefer explicit control flow, clear names, small helpers, and repository-
  declared runtime selection.
- Keep comments, docstrings, logs, exceptions, and CLI output in English.

## Dependency policy

Preserve the repository-declared dependency manager, and do not vendor
libraries or fallback dependency mirrors. For pip requirements, keep exact pins
and hashes in the owning requirements file. For another declared dependency
manager, update its canonical lock artifact and use its frozen or locked
validation command.

For pip requirements, generate the lock output with
`pip-compile --generate-hashes` and validate it with
`pip install --require-hashes -r requirements.txt`.

When choosing between stdlib and an external library, record a short decision
note in the pull request or commit description that introduces the
dependency. Record it once per shared toolkit lock when several entrypoints
use the same dependency set.

## References

Load `references/layout-and-templates.md` for a repository-aligned layout,
importable entrypoint, hash-locked requirements, or launcher guidance.

Load `references/reporting.md` when a direct-execution tool contract includes
human lifecycle output, bounded diagnostics, redaction, or final summaries.

## Testing and validation

- Preserve the declared test framework; prefer pytest for a new suite without
  one. Test real helper decisions in process and retain focused process tests
  for the public CLI, exit codes, diagnostics, and file effects.
- Name the defect each test detects; use independent expected results and
  meaningful success, error, and boundary cases. Isolate mutable state and mock
  only true external boundaries.
- Check existing coverage of the proposed defect at the relevant boundary.
  Extend an existing case table when the gap is another case of the same rule.
- Execute the documented invocation for execution contracts. Give subprocess
  tests explicit arguments, workspace, environment, and bounded timeout.
- Run focused tests first, then relevant integration and declared compatibility
  checks. Measure comparable timings before claiming gains. Load
  [Testing recipes](references/testing.md) when authoring or reorganizing tests.
- Use the declared interpreter or shared runner for focused tests and syntax
  checks. Run `py_compile` or `compileall` only over changed source paths.
- Run the declared linter on changed files. Remove unused imports it reports;
  do not suppress them with `noqa` or broader exclusions.
