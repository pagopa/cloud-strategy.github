---
name: internal-terraform
description: Use first for any Terraform/OpenTofu request unless it is clearly language-only HCL; covers operational, mixed, adoption, state, native test, CI, provider, recovery, and infrastructure-diagnosis work.
---

# Terraform/OpenTofu Wrapper

Produce one handoff for each Terraform/OpenTofu request: exactly one primary
owner, the facts that owner needs, and the narrowest check. This wrapper
provides routing guidance. The selected owner and the native runtime enforce
identity, ownership, mutation, and recovery gates.

## When to use

- Operational, mixed, adoption, state, native test, CI, provider, recovery, or
  infrastructure-diagnosis requests.
- Any Terraform/OpenTofu request whose owner is not clearly language-only.

## When not to use

- Language-only HCL or typed-configuration fixes: route directly to
  `/internal-tf`.
- Non-Terraform requests: route to the actual artifact owner.

## Rules for every route

- User instructions and root repository policy have higher precedence.
- **Unknown facts:** unless the request is language-only, a missing or conflicting
  identity, ownership, mutation, or recovery fact keeps this wrapper primary.
  Mark the fact unknown and fail closed: finish the handoff, but block the
  operation instead of guessing. Require the applicable safety gates. Infer
  neither identity nor permission.
- `antonbabenko-terraform-skill` is authoritative and read-only for Terraform
  depth that this bundle does not override.

## Workflow

Choose the owner first, then collect only what it needs.

### 1. Classify the request

Syntax ownership does not decide operational, state, or adoption semantics.

| Request | `Primary` | Skill to load |
| --- | --- | --- |
| **Language-only**, on a positive signal: HCL expressions, types, variables, outputs, formatting, typed configuration, `.tf`, `.tfvars`, `.tfvars.json`, or import-block syntax and shape only, with no state, provider operation, plan/apply, native test, CI, or cloud behavior | `/internal-tf` | `/internal-tf` |
| **Adoption or operational:** existing infrastructure, operational import assessment, state reconstruction, IaC migration, native tests, module architecture, provider operations, plans, CI-integrated roots, drift, upgrades, recovery, or risk diagnosis | `/internal-terraform` | `/antonbabenko-terraform-skill` |
| **Mixed:** HCL plus an operational or adoption concern | `/internal-terraform` | `/antonbabenko-terraform-skill`; `/internal-tf` may contribute only a separable language finding |
| **Approved import:** an approved bulk or provider-specific import | `/internal-terraform` | `/antonbabenko-terraform-skill`; execution may then go to `/internal-terraform-import` |

### 2. Collect context

- **Language-only:** go to step 4.
- **Any adoption concern, including mixed and approved-import requests:** collect
  only the facts that affect the selected route: runtime and version, changed root
  or path, desired/live/state evidence, canonical identity and ambiguity,
  ownership disposition, mutation authority, environment criticality, immediate
  risk, evidence mode, recovery status, runner path and capability, import mode,
  manifest evidence, and per-scope state boundary. Fail closed on ambiguity.
- **Any other request:** collect only the runtime/version, changed-root path,
  relevant files and providers, execution path, environment criticality, and
  immediate risk.

### 3. Load the wrapper reference

- If the request adopts existing resources or reconstructs their management, read
  [`references/existing-infrastructure-adoption.md`](references/existing-infrastructure-adoption.md).
- If it concerns operational validation, plan/apply, native tests, CI reachability,
  provider operations, lifecycle or lockfile evidence, upgrades, state or drift,
  recovery, or infrastructure diagnosis, read
  [`references/operational-validation.md`](references/operational-validation.md).
- For an approved import, read both.
- If it is language-only or only module architecture, read neither.

### 4. State the handoff

State these fields before loading the table's skill:

- `Primary`: the owner of the deliverable.
- `Reason`: the deliverable and the boundary that selected the owner.
- `Context`: the facts from step 2, with unknown facts marked.
- `Validation`: the narrowest check expected.

If the work creates or edits native Terraform/OpenTofu tests, load
`/internal-tdd` at this handoff. Select the test level, observable behavior, and
verification before drafting or editing tests. If the skill cannot be loaded,
stop before drafting or editing the tests and report the blocker. This does not
change the primary owner. Skip this handoff for language-only HCL work.

For an approved import, also use the import protocol values
`Primary = /internal-terraform` and
`Execution owner = /internal-terraform-import`, and add `Safety evidence`: the
status of identity, ownership, and recovery. Provide the approval reference,
consumer root, mode, scopes, identity, reconciliation, ownership, state, runner
path and verified capability evidence, mutation, convergence, and recovery
evidence. Write this handoff as the JSON file for the `--handoff` option of
`import-manifest-runner.sh`: use the templates and the "Handoff file" section in
`internal-terraform-import/references/import-orchestration.md`. If any evidence is
missing or ambiguous, keep this wrapper primary and block live execution.

**Complete when:** exactly one primary owner is named, every handoff field is
present or marked unknown, and any live path is blocked until its evidence is
complete.

## Boundaries

- Coordinate with `/internal-aws`, `/internal-azure`, or `/internal-gcp` only for
  an independent design or governance decision about that cloud.
- Preserve `internal-terraform` as the stable entrypoint.
- This wrapper is the overlay for `antonbabenko-terraform-skill`: put verified
  corrections and missing guidance in the reference for their branch, and remove
  an overlay once the core covers it.
