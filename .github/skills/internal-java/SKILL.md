---
name: internal-java
description: Use when Java language or source correctness, readability, resource handling, error behavior, or generic Maven/Gradle build metadata is the primary concern, including compiler release, toolchains, plugins, dependencies, reproducibility, and focused build validation. Do not use when module or domain design, API and concurrency architecture, or framework-managed runtime behavior determines correctness; route framework-neutral design to /internal-java-project and Spring Boot runtime semantics to /internal-java-spring-boot-development.
---

# Internal Java

Produce a correct, readable Java source or build-metadata change or review,
checked with the build command that the repository already uses.

## When to use

- Java source edits or reviews where language-level correctness, readability,
  control flow, resource handling, error behavior, or boundary validation is
  the main concern.
- Generic Maven or Gradle metadata, including compiler release, toolchains,
  dependency intent, plugins, and reproducibility.
- Focused Java build validation when the application or framework architecture
  is already clear.

## When not to use

- If package, module, domain, API, collaborator, or concurrency structure drives
  the work, route it to `/internal-java-project`.
- If framework-specific parent, plugin, BOM, starter, bean, configuration,
  adapter, transaction, scheduling, test-context, service-connection,
  lifecycle, or runtime semantics determine correctness, do not use this skill.
  - Route Spring Boot runtime semantics to
    `/internal-java-spring-boot-development`.
  - For another framework, such as Quarkus or Micronaut, say that no internal
    skill covers it. Work from the official documentation of the version that
    the build declares, and do not apply Spring Boot rules.
- Build-system behavior that is generic Make, YAML, or CI rather than
  Java-specific.

## Before you edit or review

- Before you recommend a version-sensitive change, find the repository's
  compiler release, Java toolchain, runtime target, Maven or Gradle wrapper,
  dependency-management mechanism, and established test stack.
- If a review needs Java-specific defect depth, read
  [`references/review-anti-patterns.md`](references/review-anti-patterns.md)
  before you report findings.

## Rules

- Keep ordinary Java logic readable: use clear names, explicit control flow,
  narrow responsibilities, safe resource handling, and meaningful error
  behavior.
- Validate external or public-boundary input before invalid state reaches core
  logic.
- Preserve established contracts for nullability, exceptions, and output.
- Keep compiler, toolchain, dependency-intent, plugin, and reproducibility
  guidance aligned with the repository's existing build.
- Prefer the checked-in wrapper and the repository's established validation
  tasks.

## Validation

- Run the nearest Maven or Gradle command already used by the repository.
- If only build files changed, run the closest syntax, dependency, or test task
  that proves the change.
- If a check cannot run, name the command and the reason in the report. Never
  report it as passed.
