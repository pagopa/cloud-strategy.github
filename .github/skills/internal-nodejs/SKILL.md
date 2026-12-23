---
name: internal-nodejs
description: Use when reviewing localized JavaScript or TypeScript changes, changing Node.js package metadata, runtime configuration, dependencies, or editing a single module within established application boundaries. Route application or service structure, adapters, and cross-module behavior to /internal-nodejs-project.
---

# Internal Node.js

Produce a localized JavaScript or TypeScript change or review, checked with the
commands that the repository already uses.

## When to use

- Review localized JavaScript or TypeScript changes for language, runtime,
  dependency, async, module-system, and resource-lifecycle defects.
- Change `package.json`, `tsconfig.json`, supported lockfiles, scripts,
  dependencies, or runtime configuration.
- Create, fix, or refactor a single module whose application boundaries and
  validation path are already clear.

This skill owns Node.js and TypeScript runtime correctness, package and
compiler configuration, dependency intent, and localized module quality.

## When not to use

- If the change spans services, APIs, handlers, modules, adapters, or tests
  across multiple application boundaries, route it to
  `/internal-nodejs-project`. Also route application decomposition,
  cross-boundary behavior, transport orchestration, application/service
  structure, adapters, cross-module behavior, and application-wide test strategy
  there.
- Frontend design, generic JSON, Docker, workflows, and infrastructure; route
  them to their domain owners.

## Rules

- For evidence-based, Node.js-specific code review depth, read
  [`references/review-anti-patterns.md`](references/review-anti-patterns.md)
  before you report findings.
- Before you choose a default, follow the repository's local conventions for
  package manager, module system, runtime, compiler, and test stack.
- Keep package metadata, scripts, dependency intent, lockfiles, and runtime
  configuration explicit and reproducible.
- Preserve the existing module system and package conventions unless the task
  explicitly changes them.
- Keep strict TypeScript boundary types. If `any` is unavoidable, justify it.
- Centralize runtime configuration.
- Keep domain invariants in code rather than environment toggles.
- Bound async resources and outbound work with timeouts, cancellation, and
  cleanup where the execution path requires them.
- Take the time limit from the project's configuration or its existing clients.
  If neither sets one, propose a value, keep it in a named constant or setting,
  and say in the report that the value is an assumption.

## Validation

- Run the repository's established package, compiler, and test commands
  nearest to the changed metadata or localized module.
- If the project has no test command, run the closest existing check, such as the
  compiler or the linter, and say in the report that no test covers the change.
  Do not add a test stack.
- If a check cannot run, name the command and the reason in the report. Never
  report it as passed.
