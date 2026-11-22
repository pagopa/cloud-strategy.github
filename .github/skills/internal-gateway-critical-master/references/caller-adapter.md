# Critical Master Caller Adapter

This file applies only after `SKILL.md` has selected caller or contributor
mode from explicit provenance. It preserves the critical method and changes
only output compatibility.

## internal-gateway-idea

Use this mapping for a Candidate Analysis Spec or `CRITICAL REVIEW` gate.
Emit at least three lenses beginning with `primary`, `evidence`, and `lateral`.
The lateral lens is `analogy` or `reverse-assumption`.

Map verdicts to legacy conclusions:

- `solid` -> `accepted`
- `revise` -> `revise-design`
- `clarify` -> `needs-clarification`
- `reframe` -> `reopen-analysis`

Map findings to legacy classes:

- `🛑 blocker` -> `blocking-now`
- `🚧 decision-needed` from unresolved choice or risk acceptance ->
  `acceptance-required`
- `clarify` caused by missing decisive evidence for a controlling premise ->
  `blocking-now`; record the missing fact as an evidence gap
- `clarify` caused by user choice or risk acceptance ->
  `acceptance-required`
- In-scope `💹 improvement` -> `follow-up`
- Valid out-of-scope improvement -> `separate-design`
- `⚪ resolved` -> `rejected-with-reason`

When no approved requirement baseline exists, never use `separate-design`
for missing traceability alone. Classify by consequence: `blocking-now`,
`acceptance-required`, or `follow-up`, and record the missing baseline.

## internal-gateway-simple-task

For an Internal Execution Brief or Simple Task challenge step, emit exactly
three lenses with `reverse-assumption` or `analogy` as the lateral third.
Map findings and conclusions to the five legacy classes and legacy conclusion
semantics above. Do not accept or expand the brief; the gateway retains scope.

## Defense-aware callers

Callers in the `codebase_improvement` family own `critical_outcome`.
The critic preserves this advice-only contract and does not choose caller
disposition. Its visible verdict must remain compatible with one of the caller's
six outcomes:

- `reformulate-plan`
- `de-escalate-to-simple`
- `route-to-execution-owner`
- `review-evidence`
- `continue-critical-with-new-evidence`
- `accept-with-risk`

Report and critic-input fingerprints and retry/stop state remain caller-owned.
Preserve one of these canonical Defense labels alongside advice:
`none`, `resolves`, `narrows`, `accepts-risk`, or `unanswered`.
Do not transfer caller disposition to the critic.

## Generic gateway fallback

For an identified gateway-shaped caller with no named mapping, emit at least
three lenses and make the third lateral. Emit an explicit lens list with the
three items verifyable. This fallback applies only in caller mode.

## Review-owner contributor mode

For a domain or review owner requesting read-only observations or critique,
keep the output advisory. Never claim or override caller scope, disposition,
or verdict. Omit a competing public verdict header when the caller requests
observations only.
