---
name: internal-terraform-import
description: Use only when /internal-terraform has handed off an approved Terraform/OpenTofu import assessment or execution with explicit scope and safety evidence.
---

# Terraform Import Execution Owner

Run one approved import assessment or execution through the bundled runner, then
report the status of every record. This skill is secondary-only:
`/internal-terraform` remains the decision owner and must issue the handoff
first. The bundle owns the provider-neutral adoption protocol. Provider and
resource logic remains in consumer-supplied adapters.

## When to use

Use only for an approved import assessment or execution after the wrapper,
`/internal-terraform`, has provided the required handoff.

## When not to use

- General Terraform semantics: route to `/antonbabenko-terraform-skill`.
- Language-only HCL: route to `/internal-tf`.
- Independent cloud design or governance: route to the relevant cloud owner.
- Every other Terraform request, including adoption policy and general
  operational validation: route to `/internal-terraform`.

## Rules for every run

- Do not infer identity, ownership, permissions, provider aliases, regions,
  backend scope, or recovery readiness.
- Default to non-mutating assessment, and require every live safety gate before
  import or apply.
- Use the consumer-supplied runner and resource adapters.
- Preserve remote Terraform state as resume evidence.

## Handoff gate

Check the handoff first.

1. Require an explicit wrapper handoff with these fields: `Primary`, `Execution
   owner`, `Reason`, `Context`, `Safety evidence`, and `Validation`.
2. `Primary` must be `/internal-terraform`, and the execution owner must be
   `/internal-terraform-import`.
3. The handoff must identify the consumer root, selected mode, scopes, identity,
   ownership, state, runner, mutation, convergence, and recovery evidence.
4. Protocol v2 is mandatory for live execution. Protocol v1 is assessment-only
   and is never converted implicitly.

If the handoff is absent, malformed, or incomplete, return to
`/internal-terraform`. Do not run lookup, state inspection, import, plan, or
apply. Reject a direct invocation without a handoff in the same way.

The runner reads the handoff as a JSON file, which the wrapper writes. The file
projects the fields above as `primary_owner`, `execution_owner`, `reason`,
`context`, `safety_evidence`, and `validation`. `context.consumer_root`,
`context.mode`, and `context.scopes` must match the top-level run fields. The
runner validates this projection for assessment and live runs before loading
adapters or inspecting state.

## Live safety gates

The disposition, plan, and exact-apply gates must hold before a live import or
apply. The records gate covers the whole live run.

- **Disposition:** validate one explicit disposition per manifest record.
  `import_candidate` and a proven `moved_candidate` are the only adoption
  dispositions.
  `absent_create`, collisions, disputed ownership, unsupported capabilities, and
  other non-adoption dispositions are deferred or stop the run.
- **Plan:** classify the machine-readable plan before mutation. Fail closed on
  `create`, `update`, `delete`, `replace`, or unknown actions.
- **Exact apply:** save one plan artifact and bind it to the run, state boundary,
  configuration, dependency lock, and artifact digest. Apply that exact artifact.
- **Records:** authorization, runtime evidence, and the completion receipt are
  separate records that share one `run_id`. Do not rewrite an authorization
  record with runtime results. The receipt links the authorization and evidence
  digests, the applied plan, final state identities, live verification,
  post-apply plan, and recovery evidence.
- **Failure:** if a live run fails, do not run or propose a state correction, such
  as `state rm`, even with approval. Return the recovery evidence and the decision
  to `/internal-terraform`.

## Run

Before any run, read
[`references/import-orchestration.md`](references/import-orchestration.md) for the
handoff file, JSONL record shape, dispositions, modes, resume, generated HCL, plan
safety, and records. Read
[`references/aws-identity-center-import.md`](references/aws-identity-center-import.md)
only if the run uses the AWS Identity Center adapter.

Invoke `scripts/import-manifest-runner.sh` from this bundle:

```text
Usage: import-manifest-runner.sh --manifest FILE --mode script|hcl --root DIR --handoff FILE --runner-adapter FILE --resource-adapter FILE [options]
Options: --runner FILE --scope SCOPE --dry-run --continue-on-error --live
```

- Pass `--mode` and `--root` explicitly; they default to `script` and the
  current directory, and must match the handoff.
- `hcl` mode requires exactly one `--scope` authorized by the handoff.
- Without `--live`, a run performs no import, apply, or state mutation. `hcl`
  mode still writes the scoped `imports.generated.tf`.
- `--dry-run` is the same as a run without `--live` and cannot be combined with
  `--live`.
- `--continue-on-error` is opt-in and still exits non-zero when any record
  fails.
- `--live` requires a protocol v2 handoff with `decision=execute` and complete
  safety evidence.

The consumer root's executable `./terraform.sh` is the mandatory default runner.
An absent, unexecutable, or capability-incomplete runner is a fail-closed stop.
The runner never falls back to direct `terraform import`. An explicit
`--runner`, and every live run, must use exactly the runner path authorized in
the handoff; `--runner` cannot replace that authorization.

The runner and resource adapters are sourced Bash files. The runner checks
these functions before use:

| Function | Required when |
| --- | --- |
| `runner_preflight` | Every run |
| `runner_state_identity` | Every run |
| `runner_plan` | Every run |
| `resolve_import_record` | Every run (resource adapter) |
| `runner_destination_exists` | `hcl` mode |
| `runner_plan_json` | Live runs |
| `runner_plan_saved` | Live runs |
| `runner_apply_saved` | Live runs |

**Complete when:** the run exits zero with every record in a terminal status,
or it stops fail-closed with the failing record, reason, and retained recovery
evidence reported.

## Final report

Report, in this order:

1. Run ID, mode, consumer root, scopes, and whether the run was live.
2. Per-record status as emitted by the runner (`imported`, `moved`,
   `skipped_already_managed`, `excluded_by_disposition`, `not_found`,
   `ambiguous`, `aws_error`, or `terraform_error`) and the runner summary
   counts.
3. Plan classification and the saved plan artifact, for live runs.
4. Paths of the authorization, evidence, recovery, and receipt records under
   `.terraform-import-adoption/`.
5. Exit status, unresolved evidence gaps, and the next required action.

Read the runner output as follows:

- `not_found` with the reason `Dry-run candidate; no import performed` is an
  import candidate, not an error. No plan has checked it yet. With any other
  reason, the adapter returned no identity. The `Not found` count includes both.
- The counts do not include `moved` or `excluded_by_disposition` records.
- Without `--continue-on-error`, a `script` assessment stops at the first failed
  record, sometimes without an `ERROR` line. Report the later records as not
  checked.
- A run that stops with `ERROR: <reason>` can end without counts. Report them as
  not printed; do not invent them.

## Maintenance

When changing this bundle, read
[`references/maintenance.md`](references/maintenance.md).
