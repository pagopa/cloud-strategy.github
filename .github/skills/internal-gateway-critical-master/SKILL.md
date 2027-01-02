---
name: internal-gateway-critical-master
description: Use when a plan, proposal, decision, design, code change, analysis, workflow, requirement, assumption set, or personal choice needs a critical challenge or counter-validation ("contro validazione") before action.
metadata:
  revision: 2026-12-31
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

| Depth | Use when | Reading | Finding target | Extras |
| --- | --- | --- | --- | --- |
| Quick | Simple, local, easy to reverse | Supplied material and named files only | 3 | None |
| Standard | Default for everything else | Plus clearly relevant local files | 5 | None |
| Deep | Hard to reverse, crosses teams or systems, high blast radius, governance or regulatory risk | As needed to test the strongest failure | 10 | Pre-mortem |

- State the chosen depth and its reason in one line. Honor a depth the user
  requests. Do not change depth on your own after choosing it.
- Stop reading when more evidence cannot change the verdict or a finding
  required before the next step.
- Keep every 🛑 finding separate. Keep every finding that must be addressed
  before the next step or needs an explicit disposition under the caller's
  gate. The caller is the user or workflow that asked for the critique; a
  disposition is its explicit decision on one finding. Exceed the finding
  target if needed; do not change depth.
- Fill remaining slots with 🚧 findings, then 💹 findings. Omit only findings
  that can wait and need no disposition. Count them in one line:
  "N more points omitted".

**Complete when:** the depth is chosen and stated.

## 1. Understand

Start from the current request and supplied material, within the reading limit
of the chosen depth. Continue with partial context; do not interview first.

- Use `failure-no-context` only when no analyzable subject or evidence exists.
  Then skip the remaining steps and emit only a title, the verdict line, and one
  request for a subject or evidence. Its label is No context (Italian: Nessun
  contesto).
- Extract the goal, proposal, key claims, constraints, success criteria,
  anti-scope, stakeholders, and dependencies.
- Identify the artifact, its phase (such as scope, design, specification,
  or release), and what the immediate next step needs. Judge that step,
  not what must be complete by release.
- Treat explicit user decisions as constraints. If two binding requirements
  conflict, cite both, state the consequence, and leave the choice to the owner.
- Separate facts, inferences, estimates, and unknowns. Label assumptions.
- When several subjects are possible, take the latest user focus.

**Complete when:** you can name the subject, current phase, and next decision.

## 2. Challenge

### Posture

- Preserve the original intent; keep it apart from constraints discovered
  during the analysis.
- Treat weak claims as hypotheses, not facts.
- Recommend the smallest change that keeps the intended value.
- Treat a mitigation as a condition to continue. Do not use it to hide that the
  proposal is weak.
- Lead with the strongest objection.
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
- **Materiality:** keep findings that change a decision, cost, risk, or
  reversibility. Keep a later check only if losing it would leave the
  deliverable materially incomplete; name the phase when it applies.
- **Source:** tie the exact claim, choice, or omission to a code line, document
  passage, or user constraint. A source about a risky configuration is not
  evidence of a defect unless the proposal selects or implies that configuration.
- **Evidence level:** mark each finding `certain`, `likely`, or `to verify`
  (Italian: `certo`, `probabile`, `da verificare`). For a 🛑 finding, also
  state what would disprove it.
- **Estimates:** give an order of magnitude for material costs, times, or
  probabilities, and label it as an estimate. Do not invent precision.
- **Regulated domains:** state that the critique is not professional advice.
- **Group:** 🛑 when proceeding as-is causes material damage; 🚧 for a
  material trade-off, evidence needed now, or a necessary correction that
  does not meet the 🛑 threshold; 💹 for a non-blocking improvement or later
  check; ⚪ when evidence closes a material concern.
  Group is not a verdict. Distinguish work needed now from work needed later.

**Complete when:** every kept finding has a group, a source, and an evidence
level, and has survived the steelman.

## 4. Verdict

Choose the first verdict that applies:

| Token | English label | Italian label | When |
| --- | --- | --- | --- |
| `reframe` | Rethink | Da ripensare | A controlling premise fails. |
| `revise` | Fix | Da correggere | A supported defect needs a bounded correction before the next step, and the correction remains necessary across plausible outcomes. |
| `clarify` | Clarification needed | Da chiarire | An open choice or missing evidence can change the current judgment or next step and must be resolved now. |
| `solid` | OK | Ok | The subject can proceed at this phase; later checks or trade-offs may remain. |

- **Revise gate:** identify what must change, what evidence establishes the
  defect, what material consequence follows now, and the smallest effective
  correction. A choice about how to apply a necessary correction does not
  override `revise`. Severity, uncertainty, or a trade-off alone cannot trigger it.
- **Clarify gate:** name the missing choice or evidence and what result would
  change the judgment. If a go/no-go question could make a known correction
  unnecessary, put the question first and make the correction conditional.
  An unresolved detail needed only later does not qualify.
- **Conflicting requirements:** use `clarify` when a precedence or exception
  decision is needed now; use `reframe` when the evidence rules out a compliant
  path under the confirmed requirements.
- **Solid gate:** test a controlling-premise reversal and the strongest
  plausible failure. Cite what cleared them for this phase. Missing decisive
  evidence for the current step prevents `solid`.

**Complete when:** one verdict is chosen with its reason.

## Report

Write in the chat language. Use short sentences and plain words.

If the report has at least one 🛑, read
[`references/blocker-diagram.md`](references/blocker-diagram.md) before writing
it. That file has the diagram template and syntax check.

### Layout

1. **Verdict line:** label, token in parentheses, one-sentence reason, and the
   decisive finding number if any. Omit the number for `solid`. For example:
   **Fix** (`revise`): the archive job deletes files the audit still needs. See
   finding 1.
2. **Context:** one line when it helps explain the judgment: subject, phase,
   and the sources or constraints tested. Include any assumption about the
   next step that changes the verdict. State depth and reason in one line.
3. **Findings:** decisive finding first, then other material findings. Include
   material residual risk and relevant later checks where they belong. Use one
   line per ⚪ resolved point, with the closing evidence. Skip overview tables
   and separate reasoning summaries that repeat findings. Do not repeat
   recommendations at the end.
4. **Redesign proposal:** only for `reframe`, close with this section (Italian:
   **Proposta di riprogettazione**). From the goal and the verified facts,
   rebuild the smallest solution that works without the failed premise and within
   every explicit user constraint. Use at most five bullets: the core idea, what
   each person or system does differently, and the first check that could disprove
   it. Write only about the new solution: for the rejected plan, evidence, or a
   check that a finding already gives, cite the finding number instead of
   restating it. Only if no design reaches the goal within every constraint, name
   what blocks it instead of relaxing it. State that the owner decides.

Number findings once across all groups. Never combine a 🛑 with another finding.
Combine 🚧 or 💹 issues only when they share cause and remedy. When you name a group in words, use its label:

| Group | English | Italian |
| --- | --- | --- |
| 🛑 | Blocker | Da bloccare |
| 🚧 | Choice or evidence needed | Scelta o prova da chiarire |
| 💹 | Improvement | Miglioramento |
| ⚪ | Resolved | Risolto |

### Finding block

**1. [Group icon] [Specific title]**

In one or two sentences, give the evidence, evidence level, and consequence, with
the source next to the claim it supports. For a 🛑, say what would disprove it.

➡️ **Suggestion:** Start with a concrete verb. Name the action and any
condition on this line. In Italian use `➡️ **Suggerimento:**`.

- **Choice:** name the decision and recommend an option with a brief reason
  when supported. Otherwise give the minimum evidence or check and say how
  its result would guide the choice. Leave the final decision to the owner.
- **`revise` or `clarify`:** in the decisive suggestion, name the next step
  that must wait and what would let it proceed, even without a 🛑. The verdict
  is not permission to proceed.
- **Later check:** name the phase on the recommendation line.
- **Blocker:** put the diagram after the suggestion. The text must stand alone.

### Blocker diagram

Every 🛑 finding has exactly one Mermaid diagram, built from the reference
template. No other diagram is needed in the report.

## Reassessment

- On an explicit second opinion, run a complete pass and integrate new
  evidence.
- When the subject or evidence changes, review only the changes and their
  consequences. Refer back to unchanged open findings in one line each;
  do not reissue their blocks.
