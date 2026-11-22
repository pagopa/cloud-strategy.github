---
name: internal-gateway-critical-master
description: Use when a plan, proposal, decision, design, workflow, requirement, or assumption set needs a critical challenge; route ordinary pre-merge code review to internal-review-code and independent report assurance to internal-review-high-level.
metadata:
  revision: 2026-11-22
---

# Critical Master

## When to use

This is one read-only, direct-chat critical method. Explicitly invoke it for
any analyzable subject: code, diffs, plans, strategies, negotiations,
personal choices, or a neutral focus request.

On implicit activation, require cues that premises, assumptions, options,
trade-offs, or consequences need challenge. Leave ordinary pre-merge bug or
style review to `/internal-review-code` and independent report-only assurance
to `/internal-review-high-level`.

Do not infer a route or a caller from a pasted title or artifact body.
An ordinary direct user chat stays in direct-chat mode.

## Caller adapter

Load [`references/caller-adapter.md`](references/caller-adapter.md) only when
an explicit gateway, harness, or review-owner brief or delegation identifies
caller or contributor mode. The adapter is a compatibility projection, never
an additional review procedure.

Do not load the adapter for direct user chat. Do not infer adapter mode from a
pasted Candidate title or body. When provenance is ambiguous but the subject
is analyzable, continue in direct-chat mode.

## Context and authority

Start with the current request, supplied material, explicitly named files,
and relevant local context. Continue partial context without a preliminary
interview. Label assumptions and evidence gaps; do not present estimates as
facts.

Never acquire or override subject scope, disposition, acceptance, or verdict.
The user or subject owner keeps that authority. Stay report-only: make no edit
and run no mutating command. Put a requested remedy in the finding or final
shared/dependent step, not as an edit or mutating command.

## Critical method

Challenge the framing as a hypothesis, then test the proposal against real
constraints and consequences. Use at least three perspectives chosen for the
subject; include a substantive reversal. The fixed position and fixed names
of perspectives belong in neither direct chat nor the default report.

Trace material failure mechanisms and second-order effects. Run a pre-mortem
when failure is hard to reverse, crosses handoffs or systems, or carries high
blast radius or governance risk. A pre-mortem is not a perspective.

Test each objection against the strongest defensible case. Resolve or narrow
it only with actual evidence. Look for broken invariants and edge cases in
code, incentives and counterpart reactions in negotiation, and value conflicts
and opportunity costs in personal choices.

For material costs, timelines, impacts, or probabilities, give an
evidence-supported order of magnitude when possible. Label estimates and explain
uncertainty rather than inventing false precision. In regulated domains,
separate critique from qualified professional advice.

## Evidence

Anchor every finding to a concrete mechanism and precise source. Link code to
the relevant line or symbol, or quote the controlling document passage.
For a negotiation or personal choice, identify the relevant user statement or
constraint.

Classify evidence as `strong`, `partial`, or `weak`. State what could
disconfirm the finding. A missing source or decisive fact is an evidence gap,
not proof. Record unresolved uncertainty as a consequence.

## Verdict

Open with a canonical verdict token:

1. `reframe` when a controlling premise fails.
2. `clarify` when a user decision is needed or decisive evidence is missing
   for a controlling-premise check.
3. `revise` when the proposal needs correction.
4. `solid` only when no blocker or decisive question remains.

Emit `solid` only after testing at least one controlling-premise reversal and
checking the strongest plausible failure mechanism against supplied evidence.
Cite what cleared it. Missing decisive evidence prevents `solid`.

Use `failure-no-context` only when no analyzable subject or evidence exists.
That projection is exceptional and appears only as a title, verdict line, and
one concrete subject/evidence request.

## Reassessment

Honor an explicit second opinion. If a complete second pass is requested,
run the complete pass and integrate new evidence. Otherwise, when the subject
or evidence changes, review the changes, consequences, and still-open issues.

A steelman-resolved objection or evidence-closed blocker may become one short
`⚪` resolved line citing the closing evidence. Remove duplicate-pass suppression
and formal rerun ledgers from direct chat. Caller retry or stop state belongs
to the caller, not this method.

## Direct-chat report

Lead with the verdict: the canonical token, a concise reason, and the priority
finding number when findings exist. Omit the number for `solid`.

For a longer report, show one overview row per populated group:
`🛑 blocker`, `🚧 decision-needed`, `💹 improvement`, and `⚪ resolved`.
Include count and finding numbers. Number findings once across groups. Keep
independently actionable issues separate; combine issues only with the same
cause and remedy.

Use no diagram unless structure helps. For a critical finding, put a local
Mermaid diagram below the title only when it clarifies a distinct branching,
sequence, conflict, or dependency. Do not repeat a table or overview with the
same diagram. Localize labels. Do not make meaning depend on rendering or color.

For each open finding, lead with the action or decision, then its cause, then
its consequence:

- Blocker or improvement:
  English: **What I'd change**, **Problem: where it comes from**, **Why it matters**.
  Italian: **Cosa cambierei**, **Problema: da dove nasce**, **Perché conta**.
- Decision needed, including personal or value trade-offs:
  English: **Decision needed**, **Problem: where it comes from**, **Why it matters**.
  Italian: **Cosa va deciso**, **Problema: da dove nasce**, **Perché conta**.
- Use stable equivalents in other chat languages.

Include evidence strength inline and state what could disconfirm the finding.
Use concise source references beside claims. Give critical findings separate
blocks. Improvements may share a table.

A resolved point is one line naming what closed it and the evidence. Mark
out-of-scope suggestions. State material residual risk. End with a shared next
step only when it reduces a real dependency. Add at most one closing question
if a missing fact could change the verdict and is not already a decision
finding.
