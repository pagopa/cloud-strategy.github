---
name: internal-python-project
description: Use when Python work changes reusable imported code, such as packages, libraries, SDKs, services, framework handlers, thin CLI adapters over package code, or their tests. Route standalone scripts and automation entrypoints to /internal-python-script, and mixed or unclear ownership to /internal-python.
---

# Python Project Skill

Produce a change to reusable imported Python code that satisfies the
[Project contract](#project-contract).

## When to use

This skill owns Python work whose primary contract is reusable imported
behavior:

- packages, libraries, applications, services, and framework-owned flows;
- thin CLI or transport adapters whose stable contract remains the imported
  project behavior;
- a toolkit `lib/` that code outside the toolkit imports or that is published
  as a package.

This skill applies the complete project baseline itself.

## When not to use

- If the work is direct execution, route it to `/internal-python-script`.
  Direct execution means standalone scripts, standalone CLIs, automation
  entrypoints, and multi-entrypoint operator toolkits, including a `lib/`
  imported only by the toolkit's own entrypoints.
- If the change touches both kinds of importer (outside consumers and
  direct-execution entrypoints), route it to `/internal-python`.
- If the contract is still unresolved, route it to `/internal-python`.

For new files, decide the contract from packaging metadata or the consumer named
in the request.

## Workflow

Contract first, then code, then observed results.

1. **Confirm the contract.** Identify the imported contract that the change
   touches: the public API, service boundary, adapter, or framework seam, such
   as a handler. Identify its consumers. **Complete when:** the imported
   contract and its consumers are named.
2. **Apply the project contract.** Follow the rules in
   [Project contract](#project-contract). If a repository convention conflicts
   with a rule, follow the rule. Where the contract says nothing, follow the
   repository's existing conventions.
   - If the project needs structured logs, typed results, adapter rendering, or
     data-versus-human output guidance, read
     `references/logging-and-reporting.md` before you write that code.
   - Before you write any code or test, or change dependencies, read the mistake
     table in `references/common-mistakes.md`.
   - If the repository has no similar module or test to imitate, read
     `references/examples.md` for a minimal module and focused test.

   **Complete when:** each changed module satisfies every contract rule.
3. **Validate.** Follow [Write the tests](#write-the-tests) and
   [Run the checks](#run-the-checks). **Complete when:** each check has an
   observed result or a named evidence gap, such as "compatibility check not
   run: interpreter missing".

## Project contract

### Repository conventions

- Follow the repository's existing framework, test naming, module layout, and
  validation commands before introducing optional patterns.
- If test naming is already defined, match it. For new test conventions, prefer
  behavior-oriented names that describe the observable contract.

### APIs, configuration, and async

- Keep public APIs and data contracts typed and explicit.
- Pass configuration through typed settings, constructor arguments, function
  parameters, or the framework's composition boundary (where the application
  builds its objects). Do not read deployment defaults inside reusable code.
- Choose async only when the workload is I/O-bound and the surrounding stack
  supports it cleanly. Keep async flows async end-to-end.

### Structure

- If separation improves observable coupling, reuse, or testability, separate
  domain, service, persistence, transport, or framework concerns. Without that
  evidence, do not impose a fixed folder tree or generic catch-all modules.
- Give each shared domain rule one decision point: one implementation that all
  its consumers use. Pass the input values it needs explicitly. Let each
  consumer own its input and output mapping.

### Logs and output

- Keep imported-module logs neutral (no terminal styling), structured, or
  framework-native.
- Return typed results, events, DTOs, or framework responses from core code.
- Omit or redact secrets and sensitive payloads in logs and reports.
- Keep human-facing rendering at an adapter boundary, such as a CLI, admin,
  report, or delivery adapter.
- Keep JSON, API responses, events, and exported files as plain data.
- Use `rich` only when a human-facing CLI contract owns that dependency. If your
  change adds it to the project's declared dependencies, give the reason in the
  final report.
- Keep comments, docstrings, logs, exceptions, and CLI output in English.

### Dependencies

- Preserve the repository's declared dependency manager.
- If pip manages the requirements, keep exact pins and hashes in the owning lock
  artifact.

## Testing and validation

### Write the tests

- If you author tests or choose tools for an invariant, read
  [Testing recipes](references/testing.md) first.
- If the repository declares a test framework, preserve it and its conventions.
  For a new suite without a declared framework, prefer pytest.
- Keep the changed imported contract under focused coverage.
- Name a representative defect each test detects, in the test name or case ID.
- Check existing coverage of that defect at the relevant boundary. If a test
  already detects it, add no new test. If the gap is another case of the same
  rule, extend the existing case table.
- If a shared rule's own table covers a boundary, such as a rounding limit, test
  only the mapping in each consumer.
- Use independent expected results, such as hand-derived values, and meaningful
  success, error, and boundary cases.
- Verify invariants and effects instead of private structure or coverage
  percentages.
- Mock a true external boundary, such as the network or the clock, only when the
  test needs isolation from it. Keep decisions and internal collaborators real.
- Isolate mutable state. Keep fixtures small with explicit cleanup.

### Run the checks

- Run focused tests first, then relevant integration and declared compatibility
  checks.
- For changed behavior, run the repository-declared syntax check, focused native
  test command, and configured linter.
- For dependency or lock changes, run the declared manager's canonical frozen or
  locked validation.
- If a check fails because of your change, fix the cause and rerun the check.
  Report any other failure.
- Remove unused imports that the linter reports. Do not suppress them with
  `noqa` or broader exclusions.
- Measure comparable timings before adding speed machinery, such as parallel
  runs or wider fixture scope, or claiming gains.
