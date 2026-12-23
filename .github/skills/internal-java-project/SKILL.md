---
name: internal-java-project
description: Use when framework-neutral Java application or library design is the primary concern, including module, package, domain, API, collaborator, concurrency, unit-test, or contract-test boundaries. Do not use for isolated language-level source changes or generic build metadata; route language and build correctness to /internal-java. Do not use for framework-managed wiring and runtime behavior; route Spring Boot runtime semantics to /internal-java-spring-boot-development.
---

# Internal Java Project

Produce a framework-neutral Java design, change, or test choice with explicit
boundaries and observable outcomes.

## When to use

- Designing or changing framework-neutral Java modules, packages, services,
  libraries, domains, APIs, handlers, utilities, or collaborators.
- Refactoring application structure where boundaries, ownership, or domain
  behavior are the main concern.
- Choosing unit, contract, or narrow integration tests for behavior that does
  not depend on a framework lifecycle.

## When not to use

- If framework-managed wiring, configuration binding, transactions, HTTP or data
  adapters, scheduling, test contexts, service connections, or runtime behavior
  determines correctness, do not use this skill.
  - Route Spring Boot runtime semantics to
    `/internal-java-spring-boot-development`.
  - For another framework, such as Quarkus or Micronaut, say that no internal
    skill covers it. Work from the official documentation of the version that
    the build declares, and do not apply Spring Boot rules.
- If an isolated Java source change or generic build metadata is the main
  concern, route language and build correctness to `/internal-java`.
- Build-system behavior that is generic Make, YAML, or CI rather than
  Java-specific.

## Project design

- For the full mistake table, read
  [`references/common-mistakes.md`](references/common-mistakes.md).
- Give modules, packages, services, libraries, domains, APIs, and collaborators
  explicit boundaries and one clear reason to change.
- Keep domain behavior separate from I/O, persistence, SDK calls, and transport
  adapters.
- Use composition and bounded polymorphism when they express the domain better
  than inheritance.
- Make required dependencies explicit and keep state immutable where practical.
- If the collaborator set grows or responsibilities mix, treat it as a review
  cue for a narrower boundary.
- Before you introduce a newer language feature, check the compiler release and
  the runtime target. Use Java features compatible with the declared project
  support and the existing codebase.
- Validate inputs and preserve established output and error contracts at public
  boundaries.
- Keep machine-readable output stable and human formatting at the CLI or UI edge.

## Concurrency

Before you decide whether generic concurrency or virtual threads are suitable,
check each of these:

- declared Java support;
- blocking-I/O workload;
- bounded downstream resources;
- context propagation;
- observability;
- representative load behavior.

Do not infer suitability from throughput claims alone.

## Tests

Select the test level from repository evidence:

| What the test must prove | Test |
| --- | --- |
| Isolated behavior | Plain unit test |
| A stable boundary | Contract test |
| A contract that needs a real external dependency | Narrow integration test |

- If mocks cannot prove serialization, persistence, protocol, or other boundary
  behavior, use real external dependencies.
- Keep setup representative and validation focused on observable outcomes.

## Validation

- Run the repository's wrapper or established compile and test commands.
- If a project linter or formatter is available, check it.
- Re-run the narrowest meaningful test set before widening validation.
