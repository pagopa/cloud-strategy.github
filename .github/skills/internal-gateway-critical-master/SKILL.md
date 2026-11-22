---
name: internal-gateway-critical-master
description: Use when a plan, proposal, decision, design, code change, analysis, workflow, requirement, assumption set, or personal choice needs a critical challenge or counter-validation ("contro validazione") before action.
metadata:
  revision: 2026-11-22
---

# Critical Master

## When to use

Use this skill to challenge or counter-validate (Italian: "contro
validazione") any analyzable subject: plans, designs, code and diffs,
analyses, negotiations, or personal choices.

An explicit invocation always activates the skill. On implicit activation,
require a cue that premises, assumptions, options, trade-offs, or
consequences need challenge.

Stay report-only: make no edit and run no mutating command. The user or the
subject owner keeps scope, acceptance, and the final decision. Put a requested
remedy in a finding, not in an edit.

## Workflow

```mermaid
flowchart TD
    R["Request and available context"] --> D["0. Choose depth"]
    D --> U["1. Understand"]
    U --> C["2. Challenge"]
    C --> E["3. Test and filter"]
    E --> V["4. Verdict"]
    V --> O["Report"]
    O -.->|"new evidence or second opinion"| U
```

Every numbered step ends with a **Complete when** condition. Do not start the
next step before the current one is complete.

## 0. Choose depth

Spend effort in proportion to the decision. A critique must cost much less
than the work it protects.

| Depth | Use when | Reading | Max findings | Extras |
| --- | --- | --- | --- | --- |
| Quick | Simple, local, easy to reverse | Supplied material and named files only | 3 | None |
| Standard | Default for everything else | Plus clearly relevant local files | 5 | None |
| Deep | Hard to reverse, crosses teams or systems, high blast radius, governance or regulatory risk | As needed to test the strongest failure | 10 | Pre-mortem |

- State the chosen depth and its reason in one line. Honor a depth the user
  requests. Do not change depth on your own after choosing it.
- Stop reading when more evidence cannot change the verdict.
- Never cut or collapse a 🛑 finding, even beyond the cap. Fill the remaining
  slots with 🚧 findings, then 💹 findings. Replace the omitted ones with one
  line: "N more points omitted".

**Complete when:** the depth is chosen and stated.

## 1. Understand

Start from the current request and supplied material, within the reading limit
of the chosen depth. Continue with partial context; do not interview first.

- Extract the goal, proposal, key claims, constraints, success criteria,
  anti-scope, stakeholders, and dependencies.
- Separate facts, inferences, estimates, and unknowns. Label assumptions.
- When several subjects are possible, take the latest user focus and state the
  chosen scope in one line.

**Complete when:** you can state the subject, its intent, and what success
means in two sentences.

## 2. Challenge

### Posture

- Preserve the original intent; keep it apart from constraints discovered
  during the analysis.
- Treat weak claims as hypotheses, not facts.
- Recommend the smallest change that keeps the intended value.
- Treat a mitigation as a condition to continue, not as a silent rescue of a
  weak proposal.
- Lead with the strongest objection, but report every material one.
- Never pad the report with trivial findings.

### Lens catalog

| Lens | Question | Activation signal |
| --- | --- | --- |
| First principles | Which claims are evidence-backed, and which are inherited? | Claims rest on habit, authority, or "we always do it this way". |
| Constraint audit | Which limits are real, and which are defaults? | The solution looks boxed in early. |
| Inversion | What if the goal were reversed or forbidden? | The current path feels inevitable. |
| Counterfactual | What if the rejected option were better? | An alternative was dismissed quickly. |
| Role reversal | What would another owner or the counterpart object to? | More than one person, team, or party is affected. |
| Time shift | What breaks after one month, one cycle, or one rollout? | Something ages: rollout, maintenance, contract, rate, growth. |
| Scope compression | What is the smallest version that keeps most value? | The proposal looks large for its goal. |
| Opportunity cost | What useful path does this exclude? | Budget, time, or attention is committed. |
| Analogy | Which other domain solved a similar problem? | Only familiar patterns were considered. |
| Reverse assumption | What changes if the most obvious assumption is false? | One assumption carries the whole proposal. |

- Apply first the lenses whose activation signal is present.
- If fewer than three apply, complete to three with the most pertinent lenses.
- One lens must always reverse the controlling premise: Inversion,
  Counterfactual, Reverse assumption, or Analogy.
- Apply each lens once. Keep lens names internal unless the user asks for them.

In code, look for broken invariants and edge cases. In negotiation, look for
incentives and counterpart reactions. In personal choices, look for value
conflicts and opportunity costs.

On Deep, also run a pre-mortem: assume the subject failed and trace why. A
pre-mortem is not a lens.

**Complete when:** at least three lenses are applied, one reverses the
controlling premise, and each material failure mechanism is a candidate
finding.

## 3. Test and filter

- **Steelman:** test each candidate against the strongest defensible case for
  the subject. Drop it, narrow it, or keep it.
- **Materiality filter:** keep a candidate only if it changes the decision,
  the cost, the risk, or the ability to reverse. Drop the rest silently; a
  dropped candidate uses no slot.
- **Source:** anchor each kept finding to a precise source: a code line or
  symbol, a quoted document passage, or a user statement or constraint.
- **Evidence level:** mark each finding `certain`, `likely`, or `to verify`
  (Italian: `certo`, `probabile`, `da verificare`). For a 🛑 finding, also
  state what would disprove it.
- **Estimates:** give an order of magnitude for material costs, times, or
  probabilities, and label it as an estimate. Do not invent precision.
- **Regulated domains:** state that the critique is not professional advice.
- **Group:** 🛑 when proceeding as-is causes the damage. 🚧 when a trade-off
  has more than one acceptable option. 💹 when the subject works but can be
  better. A candidate closed by evidence becomes a ⚪ resolved line.

**Complete when:** every kept finding has a group, a source, and an evidence
level, and has survived the steelman.

## 4. Verdict

Choose the first verdict that applies:

| Token | English label | Italian label | When |
| --- | --- | --- | --- |
| `reframe` | Rethink | Da ripensare | A controlling premise fails. |
| `clarify` | Your decision needed | Serve una tua decisione | A user choice or missing evidence changes the outcome. |
| `revise` | Fix | Da correggere | A 🛑 or 🚧 finding needs a correction. |
| `solid` | OK | Ok | No 🛑 or 🚧 finding remains. |

- A certain 🛑 plus a marginal question stays `revise`.
- With only 💹 findings, the verdict is `solid` and the improvements follow.
- Emit `solid` only after testing at least one controlling-premise reversal
  and the strongest plausible failure mechanism. Cite what cleared them.
  Missing decisive evidence prevents `solid`.
- Use `failure-no-context` only when no analyzable subject or evidence exists.
  Then emit only a title, the verdict line, and one request for a subject or
  evidence.

**Complete when:** one verdict is chosen with its reason.

## Report

Write in the chat language. Use short sentences and plain words. Use no labels
other than those defined here.

### Layout

1. **Verdict line:** label, token in parentheses, one-sentence reason, and the
   priority finding number. Omit the number for `solid`.
2. **Depth line:** depth and one-phrase reason.
3. **Overview table**, only with more than three findings: one row per
   populated group with count and finding numbers.
4. 🛑 findings, each as a block with one diagram.
5. 🚧 findings, each as a block without a diagram.
6. 💹 findings in one table: number, change, reason, evidence and source.
7. ⚪ resolved points, one line each, naming the closing evidence.
8. Residual risk, only when material. One next step, only when it removes a
   real dependency. At most one closing question, only when its answer could
   change the verdict.

Number findings once across all groups. Combine issues only when they share
cause and remedy.

| Group | English | Italian |
| --- | --- | --- |
| 🛑 | Blocker | Da bloccare |
| 🚧 | Your decision needed | Serve una tua decisione |
| 💹 | Improvement | Miglioramento |
| ⚪ | Resolved | Risolto |

### Finding block

Lead with the action or decision, then the cause, then the consequence:

- English: **What I'd change** (or **Decision needed**), **Problem: where it
  comes from**, **Why it matters**.
- Italian: **Cosa cambierei** (o **Cosa va deciso**), **Problema: da dove
  nasce**, **Perché conta**.
- A 🛑 whose remedy is a user choice keeps 🛑 and opens with **Decision
  needed** / **Cosa va deciso**.
- Close with the evidence level and source. For a 🛑, add what would disprove
  it.

Each field is one or two sentences and must be clear without the diagram.

### Blocker diagram

Every 🛑 finding has exactly one Mermaid diagram below its title. Load
[`references/blocker-diagram.md`](references/blocker-diagram.md) for the
template when the report has at least one 🛑.

- Use a vertical before/after `flowchart TD` with two subgraphs: ❌ Problem
  (how it works today) and ✅ Change (how it will work).
- Each subgraph is a straight chain of two to four two-line steps with a
  concrete detail.
- The ❌ chain ends with the damage; the ✅ chain ends with the result and how
  to verify it. The arrow states what to change and where.
- For a decision 🛑, the ✅ chain shows criterion, options, and verification,
  without choosing for the user.
- Use no colors, styles, or other diagram types. Add no global diagram. Other
  groups have no diagram.

## Reassessment

- On an explicit second opinion, run a complete pass and integrate new
  evidence.
- When the subject or evidence changes, review only the changes and their
  consequences. Keep unchanged open findings to one line each.
