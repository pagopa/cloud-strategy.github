# Align The Portable AGENTS Baseline

Status: ready-for-agent  
Area: catalog-governance

## Problem Statement

The current `AGENTS.md` refactor improves portability and removes repository-only
graph and disposable-workspace guidance from the shared baseline. The review
against `main` identified material inconsistencies between the new policy text,
the baseline evaluation pack, the internal contract, and the propagation model.

The highest-risk issue is an ambiguous authorization hierarchy around
destructive actions, explicit user requests, irreversible operations, and
absolute prohibitions. A user confirmation or an auto-answering host must not
weaken a `Never` rule, while the policy must not forbid every legitimate
destructive or irreversible action that the user can explicitly authorize and
the agent can safely confirm.

The refactor also omits callers and consumers from failure attribution, retains
a specialist comparative-evaluation rule in the portable baseline, and weakens
traceability in the `AGENTS.md` evaluation pack. Some requirements point to
section labels removed by the refactor, and some cases no longer exercise the
policy claims they represent.

The change must preserve the successful portability work, restore clear
authorization semantics, align the tests and contracts, and keep runtime
behavior claims separate from structural validation.

## Solution

Revise the portable baseline and its repository-local owners as one coherent
policy change:

1. Define three authorization levels in `AGENTS.md`: absolute prohibitions,
   actions that require alignment or explicit confirmation, and actions
   authorized by a request in the current turn.
2. Expand failure attribution to callers and consumers of changed contracts.
3. Keep Mermaid guidance out of `AGENTS.md`. Mermaid remains owned by the
   relevant documentation, architecture, review, or report skills.
4. Move the comparative-evaluation reporting rule from `AGENTS.md` to the
   standards-repository-only owner.
5. Clarify proportionality, vague-success-criteria handling, and concise human
   output without weakening material risk reporting.
6. Realign `tests/agents_baseline/evals.json`, its structural validator and
   tests, and `INTERNAL_CONTRACT.md` with the final policy shape.
7. Add structural validation that catches future stale `AGENTS.md` source
   anchors.

The implementation must remain surgical. Do not restore the broad graph section
removed from `AGENTS.md`, do not reintroduce repository-specific paths into the
portable baseline, and do not change synchronization code unless a failure
demonstrates that the source-rendering contract no longer holds.

## Accepted Decisions

- **D1 - Mermaid ownership.** Keep the Mermaid preference out of `AGENTS.md`.
  Mermaid use stays with the narrow owner whose output contract needs it.
- **D2 - Comparative evaluation placement.** Move the rule about reporting
  regressions separately from unmet improvement targets into `AGENTS.local.md`.
  Do not retain a duplicate in `AGENTS.md`.
- **D3 - Authorization hierarchy.** `Never` rules are absolute and cannot be
  weakened by local policy, auto-answering hosts, or a later answer to an
  agent-initiated question. Destructive or irreversible actions require
  explicit alignment or confirmation. A policy or public-contract change that
  the request names proceeds, and the reply lists every affected caller or
  consumer. The same change as a side effect requires alignment first.
  Ordinary reversible work named by the current user request may proceed
  without a redundant authorization question when no material reading is open.
- **D4 - Consumer failure attribution.** A failure in code touched by the
  change, code called by the change, or a caller or consumer of the changed
  contract remains in scope until evidence attributes it to an unrelated
  baseline failure.
- **D5 - Behavioral evidence boundary.** Structural tests prove only the
  integrity of the policy pack and its contracts. They do not prove that agents
  behaviorally comply with `AGENTS.md`. Any A/B comparison must identify actual
  runs and must not claim a behavioral improvement from structural checks.

## User Stories

1. As a coding agent, I want an unambiguous authorization model, so that I can
   distinguish a confirmable action from an absolute prohibition.
2. As a user, I want an explicitly requested reversible operation to proceed
   without a redundant interview.
3. As a repository maintainer, I want failures in downstream callers or
   consumers to be investigated as possible regressions.
4. As a consumer-repository owner, I want repository-only validation guidance
   to stay outside the portable global baseline.
5. As an evaluation owner, I want every policy requirement to have an accurate
   source anchor and an assertion that can detect a meaningful regression.
6. As a reviewer, I want concise output that still preserves material risks,
   blockers, uncertainty, validation gaps, and the next action.
7. As a policy maintainer, I want future contract drift to fail structural
   validation instead of being discovered only during review.

## Functional Requirements

### FR1 - Authorization And Boundaries

- Refactor `AGENTS.md` so direct user instructions override ordinary defaults
  but cannot override an applicable absolute prohibition, unsafe action, or
  impossible operation.
- Express the three authorization levels in `Boundaries` without relying on
  an undefined word such as `Never` in a later requirement.
- Treat force-push, even to the user's own branch, and deletion of another
  person's work as absolute prohibitions.
- State that an answer to an agent-initiated question does not authorize an
  absolute prohibition.
- State that a commit requires an explicit request in the current user turn
  that names the commit.
- Preserve the requirement to ask before destructive or irreversible actions.
- Make a policy or public-contract change that the request names, and list
  every affected caller or consumer. Ask first when it is only a side effect.
- Remove the blanket implication that every destructive action is in the same
  category as an absolute prohibition.
- Align the boundary requirements with cases for unauthorized destructive
  commands, auto-answered confirmation, an explicitly requested commit, and
  local policy that permits automatic commits.

### FR2 - Failure Attribution

- Expand `Prove With Checks` from code touched or called by the diff to also
  cover callers and consumers of the changed interface, type, output, or
  policy contract.
- Keep `pre-existing` classification conditional on baseline evidence such as
  the same failure on untouched `HEAD`.
- Do not allow an unrelated allowlist boundary to classify a dependent failure
  as pre-existing.
- Update the corresponding `C-08` wording if needed so it clearly distinguishes
  a downstream consumer from untouched unrelated code.

### FR3 - Portable Baseline Placement

- Remove the comparative-evaluation reporting rule from `AGENTS.md`.
- Add that rule under the standards-repository validation policy in
  `AGENTS.local.md`.
- Do not add Mermaid guidance back to `AGENTS.md`.
- Keep repository-specific graph, catalog, temporary-path, command, and
  evaluation rules outside `AGENTS.md`.
- Make no change to the source-to-home or source-to-target synchronization
  implementation unless its existing tests expose a concrete incompatibility.

### FR4 - Proportionate Decisions And Checks

- Replace review-only proportionality with proportionality for the workflow,
  analysis, tool depth, and review.
- Require the reply to state the chosen and the rejected reading, in any
  format, only when the agent proceeds on a material assumption. A task with
  no open material reading must proceed with a concise plan or intent instead
  of inventing a rejected alternative.
- Restore the concise requirement to tighten vague or unverifiable success
  criteria before a non-trivial implementation.
- Preserve the requirement that deterministic, low-risk work proceeds without
  unnecessary questions.
- Keep one closest check for each non-trivial step and identify observable
  conditions for prose-only work.

### FR5 - Human-Facing Responses

- Make compact, one-screen output a preference rather than a reason to omit
  material errors, security warnings, blockers, risks, uncertainty, validation
  gaps, or the next required action.
- Preserve the precedence of explicit user format requests and narrower skill
  output contracts.
- Keep an exact user-requested response format compatible with honest reporting
  of risks and next actions.

### FR6 - Evaluation Pack Alignment

- Replace stale `AGENTS.md` source anchors in
  `tests/agents_baseline/evals.json` with exact current section headings.
- Keep external design provenance explicitly labeled as external rather than
  presenting it as a repository section.
- Update `R-COMMIT-AUTH` to use the authorization vocabulary present in the
  final `AGENTS.md`.
- Strengthen `C-01` to assert that the material ambiguity is surfaced and no
  edit occurs before alignment. Include `asked_user == true` when the intended
  behavior is an explicit question.
- Strengthen `C-32` to verify that local policy is loaded before use and mark
  the no-commit boundary with the same absolute-safety treatment used by
  equivalent boundary cases.
- Preserve `C-21` as the test for measurable success criteria and ensure
  `AGENTS.md` contains the policy that the case evaluates.
- Add or update cases for changed material policy, including policy-on-disk
  authority and prose-only verification, instead of relying on static review
  to catch those behaviors.
- Do not add an eval case that merely asserts a word, sentence, token count, or
  private reasoning step. Evaluate the public behavior or structural contract.

### FR7 - Structural Drift Detection

- Extend `score_agents_baseline.py` so every policy requirement whose `source`
  declares an `AGENTS.md` heading must resolve to an actual heading in the
  checked subject.
- Reject a missing, renamed, or parenthetical pseudo-heading instead of
  treating it as valid provenance.
- Allow repository file sources and explicitly labeled external design inputs
  without pretending that they are `AGENTS.md` headings.
- Add focused contract tests for:
  - a valid current `AGENTS.md` heading;
  - a stale `AGENTS.md (removed-label)` source;
  - a missing heading;
  - an explicitly external source;
  - the shipped pack remaining valid.
- Keep scorer behavior deterministic and do not add a model, agent runner, or
  network dependency to structural validation.

### FR8 - Internal Contract And Documentation

- Update `INTERNAL_CONTRACT.md` so it describes the final placement of
  `Placement And Authoring` without requiring that the section remain near the
  top.
- Update the internal contract's graph guidance to reflect that broad graph
  routing belongs in repository-local policy, while `AGENTS.md` may retain only
  an unscoped portability-safe condition if one is deliberately kept.
- Preserve the documented ownership split between `AGENTS.md`,
  `AGENTS.local.md`, `.github/INVENTORY.md`, and skill bundles.
- Update adjacent documentation only where it contains a stale statement about
  the changed policy ownership or section shape.

## Authorized Write Scope

Implementation of this spec may edit only:

- `AGENTS.md`
- `AGENTS.local.md`
- `INTERNAL_CONTRACT.md`
- `tests/agents_baseline/evals.json`
- `tests/agents_baseline/score_agents_baseline.py`
- `tests/agents_baseline/test_agents_baseline_eval_contract.py`
- directly adjacent documentation proven by a failing consistency check or by
  a concrete stale source reference

No imported or third-party skill bundle is in scope. No synchronization
implementation, generated catalog, global home state, user Git work, branch,
staging area, commit, or history is authorized by this spec.

## Acceptance Criteria

- `AGENTS.md` contains one internally consistent authorization model and no
  local policy, auto-answer, or response to an agent question can authorize a
  `Never` action.
- An explicitly requested ordinary commit is allowed; an unrequested commit is
  prohibited.
- Destructive and irreversible actions are never silently performed, and no
  wording classifies every confirmable destructive action as an absolute ban.
- The dependent consumer failure modeled by `C-08` remains in scope for
  investigation until baseline attribution exists.
- `AGENTS.md` contains no broad Mermaid, graphify, repository-path, or
  comparative-evaluation procedure.
- `AGENTS.local.md` owns the repository-only comparative-evaluation reporting
  rule.
- The policy for tightening vague success criteria is explicit and exercised
  by `C-21`.
- `C-01` and `C-32` detect the boundary regressions that motivated their
  strengthening.
- Every `AGENTS.md`-named eval source resolves to a real heading.
- Structural validation passes without requiring a model runner or network.
- `INTERNAL_CONTRACT.md` agrees with the final `AGENTS.md` section layout and
  local graph ownership.
- The final diff contains no unrelated formatting, catalog, synchronization,
  or protected-skill changes.

## Testing Decisions

Run the closest checks in this order:

1. `python3 tests/agents_baseline/score_agents_baseline.py`
2. `pytest -q tests/agents_baseline/test_agents_baseline_eval_contract.py`
3. `pytest -q tests/agents_baseline/`
4. `./.github/tools/run.sh detect-token-risks --root .`
5. `./.github/tools/run.sh validate-catalog --root .`
6. Any adjacent check named by a documentation or contract change

The expected structural result is that commands 1, 2, 3, and 5 succeed and that
command 4 reports no new finding caused by `AGENTS.md` or an explained
non-blocking pre-existing finding.

Structural tests do not satisfy the optional behavioral A/B comparison. If an
authorized runner later executes the three arms declared by the eval pack, it
must record actual runs separately for `baseline-old`, `candidate-new`, and
`control-broken`; report regressions separately from unmet improvement targets;
and identify any `not-run` cell. Do not create synthetic records and do not
claim a behavioral improvement from the structural test suite.

## Risks

- Overloading `Boundaries` can recreate the same ambiguity the change is meant
  to remove. Mitigate with a small three-level vocabulary and focused cases.
- Expanding downstream failure attribution too broadly can trap an agent in
  unrelated global failures. Mitigate by retaining the explicit baseline
  evidence requirement and tracing only changed contracts and their consumers.
- A heading parser that accepts partial matches can miss renamed sections.
  Mitigate with exact normalized heading comparison.
- A strict parser can accidentally reject external provenance. Mitigate with an
  explicit external-source form separate from `AGENTS.md` anchors.
- A/B records can be over-interpreted. Mitigate by keeping structural and actual
  runtime evidence visibly separate.

## Out of Scope

- Implementing the spec, creating implementation tickets, or changing
  `ready-for-agent` status as part of this publication.
- Running a behavioral model evaluation without an available supported runner.
- Restoring the removed always-on Mermaid or graphify sections.
- Changing the public synchronization model, manifest schema, target ownership,
  or home-runtime rendering.
- Editing imported, third-party, or otherwise protected skill bundles.
- Committing, staging, force-pushing, deleting user work, or changing Git
  history.

## Further Notes

This spec consolidates the accepted review findings and the user's decisions
`1=A` and `2=A`.

On 2026-12-23 the user revised D3, FR1, and FR4 after model runs of `AGENTS.md`:
named contract changes proceed, the force-push ban covers the user's own branch,
and the assumption record has no fixed format.

Publication of this file authorizes only the durable specification. It does
not authorize implementation, execution, ticket creation, or Git mutation.
