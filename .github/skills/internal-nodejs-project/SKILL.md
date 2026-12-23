---
name: internal-nodejs-project
description: Use when creating, modifying, reviewing, or refactoring Node.js or TypeScript application behavior and structure across services, APIs, handlers, modules, adapters, or tests. Route localized changes, package metadata, and dependencies to /internal-nodejs.
---

# Internal Node.js Project

Produce a Node.js or TypeScript application change or review, checked at the
application boundary that changed.

## When to use

- Create, modify, review, or refactor application behavior across services,
  APIs, handlers, modules, adapters, or tests.
- Change boundaries between transport, domain logic, and infrastructure.
- Design or revise application-level error handling, concurrency, validation,
  or test seams.

This skill owns application composition, cross-boundary behavior,
transport-to-domain flow, infrastructure adapters, and application-level test
seams. Supporting package or runtime changes stay in scope only when the
application change requires them.

## When not to use

- Metadata-only, toolchain, dependency, compiler, or lockfile work, and other
  localized changes; route them to `/internal-nodejs`.
- Frontend design, Docker, workflows, and infrastructure; route them to their
  domain owners.

## References

- For the full mistake table, read
  [`references/common-mistakes.md`](references/common-mistakes.md).
- If you need a minimal module or test example, read
  [`references/examples.md`](references/examples.md).

## Boundaries and errors

- Keep machine-readable payloads stable and undecorated at data boundaries.
- Keep human-friendly formatting at CLI or UI boundaries only.
- Keep logs structured. If other tools consume stdout as a payload, write logs
  and progress messages to stderr, never to stdout.
- Validate external input with schema checks at API and module boundaries
  before domain logic runs.
- Classify operational failures at transport and infrastructure boundaries.
  Handle them through one central async error path instead of ad-hoc
  per-handler response logic.
- Let programmer errors fail fast and stay visible.

## Application behavior

- Keep framework wiring thin. If reuse or testing would improve, move
  request-shaping logic out of transport handlers.
- Keep async boundaries explicit between transport handlers, domain modules,
  and infrastructure adapters.
- Keep the event loop non-blocking; move CPU-heavy work to worker threads,
  queues, or external services.
- Observe intentional async outcomes, including fire-and-forget work whose
  ownership, failure handling, and lifecycle are explicit.

## Concurrency and resource lifecycle

- Use concurrency primitives only when their dependency assumptions are clear.
- Bound outbound work and clean up streams, timers, listeners, and other owned
  resources at the application boundary.
- Take the time limit for outbound work from the project's configuration or its
  existing clients. If neither sets one, propose a value, keep it in a named
  constant or setting, and say in the report that the value is an assumption.

## Test design

- Follow the repository's established test stack and keep tests focused on
  observable module, API, adapter, or boundary behavior.
- Mock external boundaries while keeping internal modules real where practical.
- Cover changed branches and boundary failure paths with the smallest meaningful
  focused test set.

## Validation

- Run the repository-native tests and the closest configured validation for the
  changed application boundary.
