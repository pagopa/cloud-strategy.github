---
name: internal-go
description: Use when creating, editing, or reviewing Go files, modules, or dependency metadata before advanced Go service depth is needed. Route deep concurrency design, service architecture, profiling, and production-readiness work to /antigravity-golang-pro.
---

# Internal Go

Produce a small, idiomatic Go change or review, checked with the Go commands
that match its scope.

## When to use

- Changes to `.go`, `go.mod`, or `go.sum`.
- Lightweight Go reviews focused on idioms, module hygiene, naming, error
  handling, or tests.
- Small Go fixes where the target package and validation path are concrete.

## When not to use

- Generic YAML, Docker, Terraform, or CI changes that merely invoke Go tooling.
- Advanced Go work. `antigravity-golang-pro` owns advanced Go architecture,
  concurrency, profiling, CLIs, services, and production readiness.

Load `/antigravity-golang-pro` only when one of these becomes the real problem:
goroutine lifecycle, channel design, memory profile, API surface, CLI
structure, service architecture, or production failure modes. Do not preload it
for routine Go edits.

## Rules

- Keep Go simple, explicit, and idiomatic.
- Preserve the package declaration and use the package name already established
  in the directory.
- Prefer early returns, useful zero values, and small interfaces near the
  consumer.
- Wrap errors with context using `%w` when propagation matters, for example when
  a caller checks for the original error.
- Use the standard library before adding dependencies unless a mature library
  clearly reduces complexity.
- Run `gofmt`. If imports changed and `goimports` is available, use `goimports`.
- Keep tests deterministic and close to public behavior.

## Validation

- Run `go mod tidy` only when dependency or module metadata intentionally
  changes.
- If the change touches one package and no exported identifier that another
  package uses, run a focused `go test` package command.
- If the repository is a Go module and the change touches two or more packages,
  or an exported identifier that another package uses, run `go test ./...`.
- If a check cannot run, name the command and the reason in the report. Never
  report it as passed.
