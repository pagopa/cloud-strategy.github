---
name: internal-subagent-contract
description: Use when writing, executing, or checking one bounded subagent handoff under the internal-subagent-contract/v1 protocol, including a DelegationBrief, the worker's semantic result, the WorkerResult, a VerificationReceipt, or a LifecycleRecord.
---

# Internal Subagent Contract

This skill defines one structured handoff between a caller and one bounded
worker, and it ships a validator for that handoff. It is a protocol, not a
router: the caller decides whether to delegate, picks the worker, owns scope
and authority, runs acceptance, and closes the work. The protocol never
selects a provider, model, skill, reviewer, retry, or acceptance decision.

V1 binds exactly one brief and one result. It proves integrity and binding;
it does not sandbox the worker or prove facts that nobody observed.

## When to use

- A caller is about to delegate one bounded task and needs a checkable brief.
- A worker received a `DelegationBrief` and must return its result.
- A caller must check a returned result, receipt, or missing result before it
  accepts, retries, or closes the work.

Keep routing, retry loops, review, and lifecycle ownership with the caller.

## When not to use

- The task fails the value gate below: the primary owner does the work locally
  and writes no brief.
- Splitting independent tasks across parallel agents: route to
  `/superpowers-dispatching-parallel-agents`.
- Running a plan task by task: route to `/internal-gateway-execute-plans` for a
  retained plan, or to `/superpowers-subagent-driven-development`.

## Roles

| Role | Owns | Produces |
| --- | --- | --- |
| Caller (producer) | Value gate, scope, authority, budgets, evidence | `DelegationBrief` |
| Worker | The bounded assignment only | Artifacts in `write_scope` and one semantic payload |
| Runtime adapter | Hashes, telemetry, persistence | `WorkerResult` and `VerificationReceipt` |
| Caller (consumer) | Acceptance, retry choice, closeout | Receipt decision or `LifecycleRecord` |

One agent may act as caller, adapter, and consumer. The worker role stays
separate: a worker never writes the receipt or decides acceptance.

## Caller: write the brief

Before you write a brief, read the DelegationBrief section of
[`references/protocol.md`](references/protocol.md). It has the full field list
and an example.

1. Pass the value gate. Delegate only when the brief can state why the work is
   autonomous, verifiable, and materially more useful than doing it locally.
   A short answer, one obvious edit, one command, or an unverifiable request
   fails the gate. Provider or model identity never satisfies it.
2. Pick the mode. Valid values are exactly `read`, `write`, and `plan`.
   - `read`: bounded evidence in, analysis out; `write_scope` is `[]` and
     `expected_output.path` is `null`.
   - `write`: one bounded implementation or artifact scope. `write` and `plan`
     need a non-empty `write_scope` that contains `expected_output.path`.
   - `plan`: one bounded draft plus a caller-owned acceptance check. The
     `value_gate` also needs non-empty `local_alternative` (the real
     primary-owner alternative) and `off_critical_path` (why the next handoff
     does not wait on this worker). The validator checks presence only; the
     caller judges substance and works locally when the comparison is weak.
3. List evidence as `fact:<inline value>` or `path:<repository-relative path>`.
   Resolved paths form the worker's read allowlist. Globs, `..`, absolute
   paths, and missing paths are rejected. Bare relative paths remain valid for
   compatibility.
4. Keep every path repository-relative. Keep `result_path` and its
   `.receipt.json` and `.lifecycle.json` siblings outside `write_scope` so the
   worker cannot write them. Budgets may be at most `attempts: 2` and
   `context_refills: 1`.
5. Run `brief` validation (see [Validation](#validation)) and fix every error
   before handing the brief to a worker.

## Worker: execute and return

1. Read only caller-authorized policy and the brief's evidence.
2. Do the one assignment. Write only inside `write_scope`. Do not invoke,
   spawn, or hand off to another agent. Run each `validation` command whose
   `owner` is `worker` and record what you observed. If you fix a failure, run
   the command again and report the last result. To also report the earlier
   failure, use `"kind": "earlier-run"` in place of `acceptance_id`.
3. Stop early with the matching status when facts, authority, capability,
   scope, or budget are missing. Do not guess the missing input.
4. Return one JSON object with exactly these ten fields and no others:

   ```json
   {
     "schema_version": 1,
     "delegation_id": "<same as the brief>",
     "status": "completed",
     "value_delivered": true,
     "summary": "one factual sentence",
     "artifacts": [{"path": "<inside write_scope>", "kind": "<artifact kind>"}],
     "evidence": [{"acceptance_id": "A1", "ref": "<file, command, or test>", "outcome": "pass"}],
     "non_blocking_findings": [],
     "remaining": [],
     "retry": {"recommended": false, "reason": "<why>", "required_new_input": null}
   }
   ```

   Leave out `brief_sha256`, `progress_signature`, and `budgets_used`; the
   adapter computes them and rejects a payload that supplies them. Artifact
   `sha256` is optional and must match the file bytes when present.
5. Set `value_delivered: true` only with an artifact or an acceptance-bound
   `pass` evidence entry. A prose summary is not value.
6. If you can run commands, run `worker-payload` from
   [Validation](#validation) before you return the payload. If it reports
   missing `pass` evidence, lower the status; never add a `pass` that you did
   not observe.

A short human summary may follow the JSON. It never replaces the JSON.

### Status selection

| Status | Use when | `retry.recommended` |
| --- | --- | --- |
| `completed` | Every acceptance item has `pass` evidence and none has `fail`, `remaining` is empty, and `artifacts` lists `expected_output.path` if the brief sets one. | `false` |
| `partial` | Some acceptance is met; `remaining` lists each gap. | `true` only with a concrete `required_new_input` |
| `failed` | The work was attempted and cannot meet acceptance. | `true` only with a concrete `required_new_input` |
| `blocked` | Authority, capability, or scope is missing. | `false` |
| `invalid_input` | The brief is contradictory, incomplete, or invalid. | `false` |
| `stalled` | Material progress repeats, so another attempt would not change the result. | `false` |

`blocked` and `invalid_input` stop the worker. Name what is missing in
`remaining` and in `required_new_input`. Minor, cosmetic, or prose-only
findings go in `non_blocking_findings`. They never justify a retry, and they do
not prevent one that has a concrete `required_new_input`.

## Caller: check and decide

If there is no worker payload, go to [No worker payload](#no-worker-payload).

1. Verify artifact bytes, declared scope, and evidence yourself. Run the
   brief's `validation` commands where you can. Do not accept a result because
   its prose sounds complete.
2. Run `compose` to write the `WorkerResult` and the receipt. If you or the
   runtime observed the validation command, add the three `--observed-*`
   options; otherwise leave them out. If `compose` fails, do not rewrite the
   worker's fields: decide whether to retry or reject.
   - Copy the observed command exactly from the brief's `validation`. `compose`
     rejects any other command.
   - If the brief declares more than one command, one observed pass does not
     prove the others, so the attestation stays `worker_claim`.
   - After `compose`, edit only the receipt. The `receipt` check fails if the
     brief, the payload, a worker field of the result, or its `budgets_used`
     changed. An estimate from memory is not telemetry, so do not add one.
3. Read each receipt attestation as `verified`, `worker_claim`,
   `unavailable`, or `failed`. A worker-declared validation stays
   `worker_claim` until the caller or runtime observes it. Missing telemetry
   stays `unavailable`.
4. Record the separate caller decision. `compose` always writes `not_decided`,
   so the handoff stays open until you edit the receipt file: set
   `caller_decision.decision` to `accepted` or `rejected`, and
   `caller_decision.evidence_ref` to your evidence. If you accept, also set the
   `caller_acceptance` attestation to `verified` with source `caller`; the
   `receipt` check fails without it. Then run `receipt`. Keep `not_decided` only if you cannot decide yet, and say what is
   missing.
5. Set `value_verified: true` only if the decision is `accepted` and every
   attestation is `verified`. Without runtime telemetry, confinement and budgets
   stay `unavailable`, so an accepted result with `value_verified: false` is
   normal. Never mark an attestation `verified` only to reach `true`.

If a runtime adapter records telemetry, read the Python API section of
[`references/protocol.md`](references/protocol.md) before composing.

### No worker payload

Run `lifecycle` to record a `LifecycleRecord`. Do not create a `WorkerResult` or
receipt for that case. `<event>` is `timeout`, `interrupted`, `unavailable`, or
`no_terminal_result`. The terminal state is `unavailable` for an unavailable
executor and `stalled` for the other events.

Result, receipt, and lifecycle files use the `.result.json`, `.receipt.json`,
and `.lifecycle.json` siblings outside the worker's `write_scope`.

V1 owns no multi-attempt lineage; `retry_eligible()` is a deprecated
caller-side helper and takes no new dependencies.

## Validation

Run commands from the repository root. `<this-bundle>` is the folder that
contains this `SKILL.md`.

```bash
python3 <this-bundle>/scripts/subagent_contract.py <command> <arguments>
```

| Command and arguments | Prints on success |
| --- | --- |
| `brief <brief.json>` | `valid` |
| `worker-payload <payload.json> <brief.json>` | `valid`; writes nothing |
| `compose <payload.json> <brief.json>` | result path, then receipt path |
| `result <result.json> <brief.json>` | `valid` |
| `receipt <receipt.json> <result.json> <payload.json> <brief.json>` | `valid` |
| `lifecycle <brief.json> --event <event> --reason "<why>"` | record path |
| `progress-signature <result.json>` | the signature |

Success is exit code `0`. An invalid file prints one error per line and exits
`1`. For an observed validation, add all three `compose` options:
`--observed-command "<command>" --observed-outcome <pass or fail>
--observed-ref "<where the output is>"`.

## Completion criteria

- The brief passes `brief` validation before any worker runs.
- The worker payload passes `worker-payload`, or the caller records why it
  could not run.
- The consumer has a receipt with every attestation state set and a separate
  caller decision, or a `LifecycleRecord` when no payload exists.
- No accepted result rests only on worker prose or unobserved claims.

## References

- [`references/protocol.md`](references/protocol.md): full schemas, receipt
  and lifecycle shapes, progress signature, prompt order, cache fields, and
  migration notes.
