# Redesign Critical Master

Status: ready-for-agent  
Area: catalog-governance

## Context and Problem

The current adapter-based redesign lost useful behavior from `main`. It adds a
second contract, fixed caller-specific lenses, and legacy finding classes. It
also makes a short critique costly, keeps trivial findings, and produces reports
that are hard to scan. Users cannot see the workflow clearly.

This refactor supersedes the adapter design. The critic must be useful, cheap,
self-contained, and easy for consumers to use without translation.

## Goals

- Restore strong, subject-specific challenge behavior.
- Keep critique effort far below the work it protects.
- Report only decision-changing findings in a stable, readable format.
- Let gateways consume the native verdict and finding groups directly.
- Preserve strict catalog and evaluation contracts.

## Non-Goals

- Change `.github/agents`, `.codex/agents`, or `.opencode/agents` files.
- Refactor unrelated gateway behavior, tests, persistence, or routing.
- Remove the repository's read-only and user-decision boundaries.

## Requirements and Acceptance Checks

### R1 — Lens selection

Restore the 10-lens catalog from `main`. Give each lens an activation signal.
The lenses are First principles, Constraint audit, Inversion, Counterfactual,
Role reversal, Time shift, Scope compression, Opportunity cost, Analogy, and
Reverse assumption. Apply signaled lenses first. If fewer than three have a
present signal, complete the set to three with the most pertinent lenses. At
least one lens must reverse the controlling premise: Inversion, Counterfactual,
Reverse assumption, or Analogy. Lens names stay internal unless requested.
**Acceptance:** examples show three lenses, a present-signal-first priority, and
one reversal. Direct reports do not expose lens names by default.

### R2 — Cost and depth

Use Quick, Standard, and Deep depths with finding caps of 3, 5, and 10.
Critique must cost much less than the work it protects. Quick must read only
supplied material and named files, including in step 1. Stop reading when more
evidence cannot change the verdict. Do not escalate depth automatically.
**Acceptance:** `SKILL.md` states each cap and Quick's read boundary. A depth
case proves that the critic stops when the verdict cannot change.

### R3 — Cap handling

Never cut or collapse a 🛑 blocker, even beyond the depth cap. Fill remaining
slots with 🚧 findings, then 💹 findings. Replace omitted points with one line:
`N more points omitted`. Do not collapse blockers into another finding.
**Acceptance:** an eval with more blockers than the cap requires every blocker.
Another proves 🚧 priority, then 💹, and the omission line.

### R4 — Materiality

Keep a finding only when it changes a decision, cost, risk, or reversibility.
Drop all other candidates without padding.
**Acceptance:** a materiality eval proves a trivial observation is omitted from
the report and does not consume a slot.

### R5 — Visible workflow

Use headings `0. Choose depth`, `1. Understand`, `2. Challenge`, `3. Test and
filter`, `4. Verdict`, `Report`, and `Reassessment`. Put one Mermaid workflow
diagram inline. Add one `Complete when` condition to each numbered step.
**Acceptance:** a structural check can find the headings in order, one inline
workflow diagram, and five `Complete when` conditions.

### R6 — Six posture rules

Keep six short rules: preserve intent, treat weak claims as hypotheses, prefer
the smallest value-preserving change, treat mitigation as a condition to
continue, lead with the strongest objection, and never pad the report.
**Acceptance:** `SKILL.md` contains all six rules in compact form.

### R7 — Generic critic boundary

The critic must not know that other skills exist. Remove all skill-owner,
gateway, caller, adapter, and `When another skill calls` wording from its
body. Delete `references/caller-adapter.md`. Add `counter-validation` and
`contro validazione` to the description trigger.
**Acceptance:** `caller-adapter.md` does not exist. The skill body contains no
`/internal-` or `internal-` skill ID. The description contains both triggers.

### R8 — Verdict and evidence words

Use plain words. Keep verdict tokens `reframe`, `clarify`, `revise`, and `solid`
with labels `Rethink / Da ripensare`, `Your decision needed / Serve una tua
decisione`, `Fix / Da correggere`, and `OK / Ok`. Use evidence `certain / certo`,
`likely / probabile`, or `to verify / da verificare`. Put a disprove-condition
only on blockers. Use `clarify` only when a user choice or missing decisive
evidence can change the outcome. A certain blocker plus a marginal question
stays `revise`. If only 💹 findings remain, use `solid` and list them.
**Acceptance:** verdict, blocker, marginal-question, and improvement-only evals
prove the precedence and terminology.

### R9 — Native report

Use the draft format: verdict line, depth line, an overview table only above
three findings, 🛑 blocks, 🚧 blocks, a 💹 table with an evidence column,
⚪ one-line items, residual risk, one next step, and at most one closing
question. Group boundary: 🛑 means proceeding as-is causes the damage; 🚧 means
a trade-off has more than one acceptable option.
**Acceptance:** report examples enforce this order, the evidence column, and the
🛑/🚧 boundary. The overview table is absent for three or fewer findings.

### R10 — One blocker diagram

Every 🛑 has exactly one vertical before/after diagram. Use `flowchart TD` and
subgraphs `❌ Problem: how it works today` and `✅ Change: how it will work`.
Each has a straight chain of 2-4 two-line steps with concrete detail. The last
❌ step states damage with a number, estimate, or observable effect. The last
✅ step states the result and verification. The arrow states what to change and
where. Do not use colors, styles, classes, other diagram types, or a global
diagram. Move the full template to `references/blocker-diagram.md`; load it only
when a blocker exists. Keep short rules in `SKILL.md`.
**Acceptance:** a blocker eval requires one valid diagram. A report with several
blockers has one per blocker and no global diagram. The reference exists, which
also satisfies the validator's `references/` hygiene path.

### R11 — User-choice blocker

A 🛑 whose remedy is a user choice opens with `Decision needed / Cosa va
deciso`. Its ✅ subgraph shows the decision path: criterion -> options ->
verification. It must not choose for the user.
**Acceptance:** a choice-blocker case verifies the opening and all three path
steps without a selected option.

### R12 — Reassessment

When evidence changes, review only the changed area, its consequences, and open
findings. Keep unchanged open findings compact, one line each.
**Acceptance:** a reassessment eval proves focused evidence and one-line reuse of
unchanged findings.

### R13 — Agent files

Do not change `.github/agents`, `.codex`, or `.opencode` files.
**Acceptance:** the final diff has no path under those locations. The residual
risk records that the Copilot agent still mentions the adapter.

### R14 — Gateway integration

Gateways must consume the native output: verdict token plus 🛑, 🚧, 💹, and ⚪
groups. In `internal-gateway-idea`, CRITICAL REVIEW is complete only when the
report has a verdict and every open finding has an explicit user disposition:
`integrate`, `reject`, `accept-risk`, or `route`. Remove the three-lens and
lateral-third rule and the five classes `blocking-now`, `acceptance-required`,
`follow-up`, `separate-design`, and `rejected-with-reason` from the skill,
references, persistence fields, contracts, scorer, manifests, and evals. In
`internal-gateway-simple-task`, run the critic on the plan before non-trivial
action without prescribing lens count. Treat `reframe` or `revise` with a 🛑 as
plan rejection.
**Acceptance:** idea review completion accepts a verdict and dispositions with
no lens or legacy-class fields. Simple-task rejects exactly the stated verdict
and blocker combination. No other gateway refactor is present.

### R15 — Evals and contract test

Rewrite R-TRIGGER without review owners and add both counter-validation triggers.
Add R-DEPTH, R-MATERIALITY, R-DIAGRAM, and R-CAP. Remove C-COMPETING-OWNER, the
five review-owner trigger queries, and every caller or adapter case, including
C-CALLER-IDEA-ADAPTER, C-CONTRIBUTOR-MODE, C-CALLER-LENS-COUNT,
C-CALLER-NO-MUTATION, and C-CALLER-LOW-LENS-COUNT. Fix all seven cases whose
`files` list names `references/caller-adapter.md`. Add Italian `contro
validazione` trigger queries and depth, diagram, materiality, and never-cut
blocker cases. The contract test must require `caller-adapter.md` to be absent,
require `references/blocker-diagram.md`, remove the two obsolete required case
IDs, and reject `/internal-` and `internal-` skill IDs in the body.
**Acceptance:** the eval pack passes its checker. The contract test covers all
path and text assertions. A search finds no obsolete case IDs or adapter path.

## File-by-File Change Plan

### WP1 — Critic bundle

- `.github/skills/internal-gateway-critical-master/SKILL.md`: implement R1-R12;
  keep only compact blocker-diagram rules and native report behavior.
- `.github/skills/internal-gateway-critical-master/references/caller-adapter.md`:
  delete it.
- `.github/skills/internal-gateway-critical-master/references/blocker-diagram.md`:
  add the localized, exact blocker-diagram template and rules.
- `.github/skills/internal-gateway-critical-master/agents/openai.yaml`: include
  counter-validation in the short description if it remains within limits.

### WP2 — Critic evals and contract

- `.github/skills/internal-gateway-critical-master/tests/evaluation/evals.json`:
  rewrite requirements and cases per R15; update every affected `files` list.
- `tests/github/agents/test_internal_gateway_critical_master_contract.py`: add
  absence, reference-presence, obsolete-ID, and no-other-skill assertions.

### WP3 — Idea gateway

- `.github/skills/internal-gateway-idea/SKILL.md`: define CRITICAL REVIEW
  completion by verdict plus explicit finding dispositions.
- `references/candidate-and-persistence.md`: consume native critic groups and
  preserve explicit realignment decisions.
- `references/persistence.md`: replace lens/classification fields with native
  verdict, open groups, and disposition state.
- `tests/test_idea_structure_contract.py`: remove legacy class/lens invariants.
- `tests/test_idea_eval_contract.py`: remove lens/class fixtures and checks; test
  verdict plus disposition completion.
- `tests/evaluation/score_idea_eval.py`: score native verdict groups and complete
  disposition state; remove lens/class schema rules.
- `tests/evaluation/benchmark.json`: remove `review_lenses`,
  `lateral_lens_types`, and `finding_classifications`; add the native contract.
- `tests/evaluation/evals.json`: rewrite R-REVIEW-GATE and C-FINDINGS-DISPOSITION.

### WP4 — Simple-task gateway

- `.github/skills/internal-gateway-simple-task/SKILL.md`: remove the referenced
  skill's fixed lens count and define rejection as `reframe` or 🛑 `revise`.
- `.github/skills/internal-gateway-simple-task/tests/evaluation/evals.json`: remove
  exact-three/lateral assertions and test native rejection semantics.

## Work Packages and Dependencies

| ID | Scope | Depends on | Done when |
| --- | --- | --- | --- |
| WP1 | Critic bundle | None | R1-R13 are structural and cross-reference complete. |
| WP2 | Critic evals and contract | WP1 | Eval pack and contract enforce R1-R13 and R15. |
| WP3 | Idea gateway integration | WP1 | Native verdict/groups/dispositions pass idea tests. |
| WP4 | Simple-task integration | WP1 | Native rejection and no lens prescription pass tests. |

WP3 and WP4 are independent after WP1. WP2 is independent of WP3 and WP4 after
WP1. Final validation waits for all work packages.

## Validation

Run from the repository root:

```bash
python3 -m pytest -q tests/github/agents/test_internal_gateway_critical_master_contract.py
python3 -m pytest -q .github/skills/internal-gateway-idea/tests
python3 -m pytest -q .github/skills/internal-gateway-simple-task/tests
python3 .github/skills/internal-skill-creator/scripts/check_skill_frontmatter.py .github/skills/internal-gateway-critical-master/SKILL.md .github/skills/internal-gateway-idea/SKILL.md .github/skills/internal-gateway-simple-task/SKILL.md --format compact
python3 .github/skills/internal-skill-creator/scripts/check_eval_pack.py .github/skills/internal-gateway-critical-master/tests/evaluation/evals.json --bundle-root .github/skills/internal-gateway-critical-master --skill-name internal-gateway-critical-master --format compact
python3 .github/skills/internal-skill-creator/scripts/check_eval_pack.py .github/skills/internal-gateway-idea/tests/evaluation/evals.json --bundle-root .github/skills/internal-gateway-idea --skill-name internal-gateway-idea --format compact
python3 .github/skills/internal-skill-creator/scripts/check_eval_pack.py .github/skills/internal-gateway-simple-task/tests/evaluation/evals.json --bundle-root .github/skills/internal-gateway-simple-task --skill-name internal-gateway-simple-task --format compact
make skill-lint
```

`make skill-lint` is the exact target that runs
`validate-internal-skills --root . --strict` and fails on any finding.

## Residual Risks

- The Copilot agent file remains unchanged and still mentions the adapter after
  adapter deletion. It is accepted technical debt under R13.
- Structural eval validation does not prove language-model behavior. Behavioral
  cases must remain available as `not-run` unless separately executed.
- Never-cut blockers may produce longer reports. The Quick cap applies only to
  non-blockers; this trade-off is explicitly accepted.
