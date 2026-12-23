---
name: internal-java-spring-boot-development
description: Use when Spring Boot-specific framework or runtime semantics determine correctness, including parent, plugin, BOM, starter, auto-configuration, bean wiring, configuration binding, HTTP or data adapters, scheduling, transactions, test contexts, service connections, or virtual-thread enablement. Route ordinary Java source work and generic Maven/Gradle metadata to /internal-java, and framework-neutral application or library design to /internal-java-project.
---

# Internal Spring Boot Development

Produce a Spring Boot change or review that fits the project's active Boot line
and is checked in the smallest Spring context.

## When to use

- Spring Boot behavior determines correctness: dependency management, bean
  wiring, configuration binding, HTTP or data adapters, scheduling,
  transactions, test contexts, service connections, or virtual-thread
  enablement.
- The task depends on Boot parent, plugin, BOM, starter, auto-configuration,
  lifecycle, annotation, context, or executor semantics.

## When not to use

- If no Spring Boot-specific behavior determines the outcome, route ordinary
  Java source correctness or generic Maven/Gradle metadata to `/internal-java`.
- Route framework-neutral module, package, domain, API, collaborator,
  concurrency, or test design to `/internal-java-project`.

## Rules

- Keep framework-managed adapters at the edge and domain behavior in plain
  collaborators that remain easy to test.
- Use explicit required dependencies, typed configuration, focused stereotypes,
  and narrow transaction boundaries.
- Keep controllers thin: validate input, map transport types, delegate once,
  and preserve the established response contract.
- Keep services focused on business behavior. If the framework adds no value,
  use plain collaborators.
- Bind and validate structured configuration at startup.
- Keep configuration holders focused on environment binding rather than service
  behavior.
- Preserve framework misconfiguration as an observable startup or test failure;
  do not mask it with defensive fallbacks.
- Follow the existing properties/YAML format and project conventions unless a
  migration is part of the task.

## Workflow

1. Identify the active Boot line, Java compatibility, build parent or plugin,
   wrapper, and framework surface. Before you rely on version-sensitive
   behavior, check the current project and official documentation. If the
   official documentation is not reachable, rely only on the versions that the
   project declares, and report the behavior as not verified.
2. Decide which branch is active. Load only the matching reference:

   | The task is mainly about | Reference |
   | --- | --- |
   | HTTP/configuration: controllers, request/response DTOs, validation, exception mapping, or application configuration | [`references/http-config.md`](references/http-config.md) |
   | Persistence/data or testing: repositories, test slices, containerized integration tests, or data-access boundaries | [`references/testing-and-data.md`](references/testing-and-data.md) |
   | Dependency management, bean wiring, scheduling, startup behavior, runtime execution, or virtual-thread enablement | [`references/runtime-semantics.md`](references/runtime-semantics.md) |
   | Transactions | Both `references/testing-and-data.md` and `references/runtime-semantics.md` |

3. Make the change or review with the [Rules](#rules).
4. Choose the smallest Spring context that proves the framework behavior. Use
   the checked-in wrapper and repository task for validation.

## Validation

- Identify the project's existing Java build and test command before running it.
- If the project has a checked-in wrapper, use it: `./mvnw` or `./gradlew`. This
  wins over a document that names `mvn` or `gradle`. Use the global command only
  if the project has no wrapper.
- Validate the smallest affected context before widening scope.
