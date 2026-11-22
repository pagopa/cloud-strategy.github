# Redesign Critical Master

Status: ready-for-agent  
Area: catalog-governance

## Problem Statement

The user relies on Critical Master to challenge everything from code to
high-level strategy, negotiations, and personal decisions. The current skill
routes away some of those subjects and asks for a fixed lens order, layered
finding labels, and formal rerun tracking. Its report format also requires a
separate read. The risk is that producing the expected report takes priority
over finding the real problem.

In chat, the reader needs to see what to decide first, how a problem arises,
and where to check the evidence. A long list, an unexplained test identifier,
or one diagram shared between unrelated problems makes that harder.

The redesign must make criticism more useful, not merely shorten the prompt.
It must also preserve the review gates that already depend on the current
caller contract.

## Solution

Use one self-contained, read-only critical method that adapts to the subject.
Challenge the framing, test the proposal against real constraints and
consequences, try a meaningful reversal, and check each objection against the
strongest defense. Report only what matters, with enough evidence to judge it.

Use the simpler direct-chat vocabulary and layout in `SKILL.md` by default,
requiring no secondary read in ordinary chat. Where a gateway, scoring harness,
or review owner requires an existing caller or contributor contract, load a
compact on-demand `references/caller-adapter.md` to adapt the output without
changing the critical method or requiring changes to that caller.

The minimum adapter-loading criterion must live directly in `SKILL.md` so the
decision is not circular: a two- or three-line provenance rule loads the
adapter only for an explicit gateway, harness, or review-owner brief or
delegation. An ordinary direct user chat does not load it. Do not infer
adapter mode merely from a pasted artifact title or body, including a
Candidate; invocation provenance controls the decision.

## User Stories

1. As a developer, I want to challenge code or a diff directly, so that I can
   test its assumptions and invariants without being sent to a different skill.
2. As a strategist, I want the critic to question the problem itself, so that I
   do not optimize a solution to the wrong problem.
3. As a negotiator, I want it to consider my alternatives and the other party's
   likely response, so that I can see where a deal may fail.
4. As a person weighing a choice, I want it to respect my stated values and show
   who bears each cost, so that I can judge the trade-offs myself.
5. As a user in a regulated domain, I want uncertainty and the need for qualified
   verification called out, so that I do not mistake critique for expert advice.
6. As a user with incomplete context, I want a useful first pass that labels its
   assumptions, so that missing data does not turn into a preliminary interview.
7. As a reader, I want to distinguish blockers, decisions, and improvements,
   so that I know what can wait.
8. As a reader, I want to see the evidence and what could overturn a finding,
   so that I can separate a demonstrated problem from a plausible concern.
9. As a decision-maker, I want a solid proposal to pass without invented
   objections, so that the critic does not create unnecessary work.
10. As a returning user, I want a requested second opinion or a focused review
    of changed evidence, so that I can see why a previous blocker still stands
    or no longer applies.
11. As a gateway owner, I want my existing review contract respected, so that I
    do not need to rewrite my gate or scoring harness.
12. As a review owner, I want to be able to call Critical Master as a
    read-only contributor without ceding the review's scope or verdict.
13. As a user requesting a critique, I want it in the language of the chat and
    without edits, so that I can act on it separately.
14. As a user, I want to say “look at this diff from an operational perspective”,
    so that I can direct the analysis without learning a set of modes.
15. As a reader facing several findings, I want the priority decision, the count
    by type, and numbered details, so that I can go straight to the relevant point.
16. As a decision-maker, I want a diagram at the start of a critical finding
    when structure, branching, sequence, or conflict clarifies the explanation,
    and the supporting passage beside the claim, so that I can understand and
    verify the explanation.

## Implementation Decisions

- **D1, D8 — Scope and discovery.** Remove domain-based `Route away` rules
  for direct and delegated critique. Distinguish explicit invocation from
  implicit activation:
  - On **explicit invocation**, accept any analyzable subject—including code,
    diffs, existing artifacts, strategies, negotiations, personal choices, and
    neutral focus requests such as “look at this diff from an operational
    perspective”.
  - On **implicit activation**, require cues that the user wants to challenge
    premises, assumptions, options, or trade-offs. Leave ordinary pre-merge
    defect or style reviews to `/internal-review-code` and independent
    report-only document assurance or compliance reviews to
    `/internal-review-high-level`.
  - Do not wire the critic into either specialist review workflow in this
    change, and verify non-collision against both specialist review trigger
    packs before adoption.
- **Focus.** Infer a useful perspective from the request and evidence. An
  explicit focus in ordinary language takes precedence. On the same change,
  “focus on the code” can lead to checking duplicate-event handling, while
  “focus on operations” can lead to checking how an operator detects and
  recovers from that duplicate. Use one critical method. The focus guides
  evidence selection and questioning. Report length follows the findings.
- **D2, D5 — Caller and contributor compatibility.** Keep caller adaptation in
  an on-demand local reference (`references/caller-adapter.md`) loaded only in
  caller or contributor mode, never as a second review procedure and never
  loaded in ordinary direct chat. Put the minimum loading criterion directly
  in `SKILL.md`, based on invocation provenance: load on an explicit brief or
  delegation from a gateway, harness, or review owner; do not load for direct
  user chat or infer caller mode from only a pasted title or artifact body.
  Only after that criterion selects adapter mode should `SKILL.md` load
  `references/caller-adapter.md`. Because frozen callers do not pass all
  expected schema tokens in their prompts, the adapter must define complete
  mappings:
  - **`internal-gateway-idea` caller mode** (invoked for a Candidate Analysis
    Spec or `CRITICAL REVIEW` gate): emit at least three lenses beginning with
    `primary`, `evidence`, and `lateral` (with lateral type `analogy` or
    `reverse-assumption`), map verdicts to legacy conclusions (`solid` →
    `accepted`, `revise` → `revise-design`, `clarify` →
    `needs-clarification`, `reframe` → `reopen-analysis`), and map findings by
    substance to the five legacy classes:
    - `🛑 blocker` → `blocking-now`
    - `🚧 decision-needed` (unresolved choice or risk acceptance) →
      `acceptance-required`
    - `clarify` caused by decisive evidence missing for a controlling-premise
      check → `blocking-now`, with the missing fact recorded as an evidence
      gap. A `clarify` caused by a user choice or risk acceptance remains
      `acceptance-required`.
    - `💹 improvement` (in-scope non-blocking) → `follow-up`
    - `💹 improvement` (valid out-of-scope, outside an approved requirement
      baseline) → `separate-design` — preserving the no-baseline rule: when no
      approved requirement baseline exists, classify by consequence
      (`blocking-now`, `acceptance-required`, or `follow-up`), never
      `separate-design` for missing traceability alone, and record the missing
      baseline as an evidence gap
    - `⚪ resolved` (steelman-resolved or evidence-closed) →
      `rejected-with-reason`
  - **`internal-gateway-simple-task` caller mode** (invoked on an Internal
    Execution Brief or Simple Task challenge step): emit exactly three lenses
    with a lateral third (`analogy` or `reverse-assumption`) and legacy
    conclusion/blocking semantics without accepting or expanding the brief.
  - **Defense-aware callers** (including
    `tests/internal_gateway/codebase_improvement/`): the caller owns
    `critical_outcome`, using its six outcomes (`reformulate-plan`,
    `de-escalate-to-simple`, `route-to-execution-owner`, `review-evidence`,
    `continue-critical-with-new-evidence`, `accept-with-risk`) plus report and
    critic-input fingerprints and retry/stop state. The adapter preserves the
    five canonical `Defense` labels (`none`, `resolves`, `narrows`,
    `accepts-risk`, `unanswered`) alongside its advisory verdict, so the
    unchanged caller can emit a valid `(critical_outcome, defense)` pair
    without transferring caller disposition to the critic.
  - **Generic or unidentified gateway fallback:** when provenance identifies a
    gateway-shaped caller but no named mapping applies (including
    `C-CALLER-LOW-LENS-COUNT`), emit at least three lenses even if the caller
    asks for fewer, make the third lens lateral (`analogy` or
    `reverse-assumption`), and emit an explicit lens line whose list and third
    item can be verified. This fallback is caller-mode output only; it does
    not restore the legacy fixed lens line in direct chat.
  - **Review-owner or domain-owner contributor mode (US12)** (e.g.
    `internal-gcp` or a future review wrapper requesting read-only critique):
    keep output strictly advisory, never claim or override the caller's scope,
    disposition, or verdict, and omit a competing public-verdict header when
    the caller requests observations or critique only.
  - Leave all callers and their scoring contracts unchanged. The caller or user
    retains scope, disposition, and acceptance.
- **D3 — Critical method.** Use at least three perspectives chosen for the
  subject, including a substantive reversal, without assigning it a fixed
  position in the default report. Question the user's framing as a hypothesis.
  Trace material failure mechanisms and second-order effects; run a pre-mortem
  when failure would be hard to reverse, crosses multi-party or system
  handoffs, or carries high blast radius or governance-breach risk. Weigh
  reversibility and downside before recommending a safeguard. Test objections
  against the strongest defensible case for the proposal; require no minimum
  number of findings. Guard against false `solid` verdicts: emit `solid` only
  after explicitly testing at least one controlling premise reversal and
  checking the strongest plausible failure mechanism against the supplied
  evidence, citing what cleared it.
- **D3 — Domain and evidence.** Look for broken invariants, edge cases, and
  accidental complexity in code; incentives, alternatives, and counterpart
  reactions in strategy and negotiation; value conflicts, opportunity costs,
  and who bears them in personal or ethical choices. In regulated domains,
  distinguish critique from qualified advice. Anchor each finding to a
  concrete mechanism, indicate whether the evidence is `strong`, `partial`, or
  `weak`, and state what could disconfirm it. For material costs, timelines,
  impacts, or probabilities, give an evidence-supported order of magnitude
  when possible. Label estimates and explain when a quantity cannot be
  estimated without false precision.
- **D4, D5 — Verdict and no-context failure.** Stay report-only, including when
  a fix is requested. Start with the available context. Use
  `failure-no-context` only when no analyzable subject or evidence exists; in
  that case, emit only a localized title, a verdict line naming
  `failure-no-context`, and one concrete action requesting the subject or
  decisive evidence (no findings, diagrams, or lens line), so
  `C-NO-CONTEXT` remains a `files`-only migration. Apply verdict precedence in
  this order: `reframe` when a controlling premise fails, `clarify` when a
  user decision is needed or decisive evidence is missing to verify a
  controlling premise, `revise` when the proposal needs correction, and
  `solid` when no blocker or decisive question remains. A missing decisive
  fact, including a case such as `C-PARTIAL-CONTEXT`, prevents `solid` without
  proof. Show the canonical verdict token visibly in the opening line. The
  user or caller authorizes action. Use the direct chat layout below unless a
  caller or contributor contract applies.
- **D6 — Reassessment.** Honor an explicit request for another critique. When
  a user explicitly requests a complete second opinion and supplies new
  evidence, the complete-pass request takes precedence: run a full pass and
  integrate the new evidence. Otherwise, when the subject or evidence changes,
  focus on the changes, their consequences, and still-open issues. Use a short
  `⚪` line when useful to show what evidence closed a prior blocker or resolved
  an obvious objection. Remove the digest and suppression protocol from the
  critic. For an admitted request, the critic performs the requested review.
  **Accepted residual risk:** `internal-gateway-simple-task` already caps
  retries at one reformulation on new evidence, whereas `internal-gateway-idea`
  currently has no unchanged-input rerun guard; while `internal-gateway-idea`
  remains unchanged, re-invoking its `critical review` action without new
  evidence will run a second full pass.
- **D7 — Catalog assets.** Consolidate the direct-chat method, verdict rules,
  `failure-no-context` projection, and report layout into `SKILL.md` (target
  ~120–150 lines, staying well under the repository validator limit of 220
  non-empty body lines without cutting substantive guidance). Put the two- or
  three-line provenance rule there as the minimum adapter-loading criterion:
  explicit gateway, harness, or review-owner brief/delegation selects the
  adapter; ordinary direct user chat does not, and a pasted Candidate title or
  body never qualifies by itself. Remove the mandatory
  `references/report-formats.md` and place caller/contributor compatibility in
  the on-demand `references/caller-adapter.md`. Align:
  - `SKILL.md` frontmatter `description` (trigger-first, starting with
    `Use when ...`);
  - `agents/openai.yaml` (`short_description` 25–64 chars, `default_prompt`
    <= 60 words containing `$internal-gateway-critical-master`);
  - all three native agent definitions
    (`.github/agents/internal-gateway-critical-master.agent.md`,
    `.codex/agents/internal-gateway-critical-master.toml`,
    `.opencode/agents/internal-gateway-critical-master.md`), removing
    references to the legacy fixed lens-line layout and the unconditional
    obligation to put every remedy under the report's next actions. Replace
    that obligation with guidance to place remedies in the report's
    recommendations/actions without edits or mutating commands. Preserve
    read-only permissions, the exact six Copilot `##` headings, and the `"Use
    this agent when"` description prefix required by contract tests;
  - `.github/agents/README.md`.
  Do not migrate catalog or sync paths or rewrite unrelated evaluation packs.

### Direct chat report

1. **Lead with the verdict.** Open with the canonical verdict token (`reframe`,
   `clarify`, `revise`, or `solid`), the concise reason, and the priority
   finding number even when it appears in a later group. Omit that number when
   there are zero findings (`solid`). For a `solid` proposal, the verdict and
   the decisive evidence that cleared the strongest objection can be the entire
   report.
2. **Show the overview when it helps navigation.** For a longer report, use
   one row per populated group with its count, finding numbers, and practical
   implication. Localize the group names for 🛑 `blocker`, 🚧 `decision-needed`,
   💹 `improvement`, and ⚪ resolved points. Every `🚧 decision-needed`
   represents a verdict-controlling decision; non-controlling trade-off notes
   belong under `💹 improvement`. Number findings once across groups. Combine
   symptoms with the same cause and remedy. Keep independently actionable
   issues separate. Count resolved points separately from open work.
3. **Choose one useful diagram level.** By default, use either an overview
   diagram near the top or local per-finding diagrams, not both. Use Mermaid
   only when dependencies, order, branching, state conflict, or choices explain
   a distinct relationship that prose obscures. A reader must understand the
   priority from the opening text even if the client cannot render the
   diagram.
4. **Use per-finding Mermaid diagrams only when the local structure is
   distinct.** For a critical finding (`🛑 blocker` or `🚧 decision-needed`),
   put a local Mermaid diagram below the title when it explains a relationship
   that the overview or summary table does not already convey. Include both an
   overview and a local diagram only when each clarifies a different
   dependency. Omit local diagrams for linear factual contradictions, and never
   repeat the same dependency across the summary table, overview, and local
   diagram. On an explicit diagram request, honor it when there is a
   representable relationship; otherwise explain briefly in prose that no
   useful structure exists. Label assumptions and use short labels in the chat
   language.
5. **Keep the agreed field order and canonical labels.** For each open finding,
   lead with the action or decision, then the origin of the problem, then its
   consequence, and include evidence strength (`strong`, `partial`, or `weak`)
   and what could disconfirm the finding inline within the block:
   - For `🛑 blocker` and `💹 improvement`, use the canonical labels:
     - English: **What I'd change**, **Problem: where it comes from**, **Why it
       matters**
     - Italian: **Cosa cambierei**, **Problema: da dove nasce**, **Perché conta**
   - For `🚧 decision-needed` (and personal or value-tradeoff choices where the
     user holds authority), lead with the decision options, who bears each
     cost, and an optional suggested default without claiming authority:
     - English: **Decision needed**, **Problem: where it comes from**, **Why it
       matters**
     - Italian: **Cosa va deciso**, **Problema: da dove nasce**, **Perché conta**
   Use stable equivalents in other chat languages. Titles must name the issue
   in plain words. Put a technical identifier in the source reference when
   useful. Describe the mechanism directly, in a colleague's voice. Name the
   perspectives used briefly when they help the reader interpret the finding.
6. **Scale detail to the decision.** Give each critical finding its own block.
   Related improvements can share a table with the same three fields. Mark
   out-of-scope suggestions. A resolved point takes one line stating what
   closed it and the evidence. Omit empty groups. State a material residual
   risk with its consequence. Use a final next step only for a shared action or
   dependency. Add at most one closing open question for a missing fact that
   could change the verdict when it is not already captured by a
   `🚧 decision-needed` finding.

### Evidence and lightweight tooling

Place the most precise available reference beside the claim it supports. For
code, link to the relevant line or symbol. For a document, link to the section
or quote the passage. For a negotiation or personal decision, identify the
user's relevant statement or constraint. When drawing an inference, name the
fact it rests on, label evidence strength (`strong`, `partial`, or `weak`), and
state what could overturn it. If a source is unavailable, state the gap. Plain
chat with supplied material must remain a supported entry point.

Use existing read and search capabilities to retrieve the cited passage with
enough surrounding context. Keep any automated evaluation helper for checking
local link resolution or Mermaid rendering outside the invocation path; such a
helper does not exist in `.github/tools/run.sh` today and is optional / out of
scope for the first implementation. A reviewer judges whether the cited passage
supports the claim and whether any included diagram explains the issue.

## Testing Decisions

- **Required contract checks for implementation.** Run the repository checks:
  - `./.github/tools/run.sh validate-internal-skills --skill internal-gateway-critical-master --strict`
    (`--strict` is required so warnings such as `heavy-skill-body > 220` fail
    the check; this validator enforces the body limit, trigger-first
    description, `short_description` length of 25–64 characters,
    `eval-pack-stale-source`, and `eval-pack-prompt-copied`);
  - `./.github/tools/run.sh detect-token-risks --root .` and
    `./.github/tools/run.sh validate-skill-change-scope` (when validating
    already committed deltas, use `--base-ref <base>`);
  - pytest contract suites for
    `tests/github/agents/test_internal_gateway_critical_master_contract.py`,
    `tests/internal_gateway/test_gateway_openai_metadata.py`,
    `.github/skills/internal-gateway-idea/tests/`, and
    `tests/internal_gateway/codebase_improvement/`;
  - `test_gateway_openai_metadata.py` specifically checks that
    `agents/openai.yaml` `default_prompt` is at most 60 words. Separately,
    `eval-pack-stale-source` checks explicit `file.md#Heading` anchors,
    `eval-pack-prompt-copied` rejects 7 or more consecutive words copied in
    common, and every `files` entry in `evals.json` must remain strictly inside
    the skill bundle (no `../`).
- **Before-and-after loaded context measurement.** Measure total loaded bytes
  and estimated tokens **by invocation mode** rather than relying on
  `.github/scripts/benchmark-skill-tokens.py` alone (which measures `SKILL.md`
  only and omits the current mandatory `references/report-formats.md`):
  - Direct chat: before = `SKILL.md + references/report-formats.md`; after =
    `SKILL.md`.
  - Caller / contributor mode: before = `SKILL.md + references/report-formats.md`;
    after = `SKILL.md + references/caller-adapter.md`.
  Use loaded size as evidence of consolidation, not proof of analytical
  quality.
- **Required evaluation-pack alignment
  (`.github/skills/internal-gateway-critical-master/tests/evaluation/evals.json`).**
  Update all 9 `requirements` (`R-*`) and their `source` heading anchors to the
  consolidated `SKILL.md` and `references/caller-adapter.md` (removing all
  references to `references/report-formats.md` and avoiding verbatim prompt
  copying from `SKILL.md`). Apply this complete case-level migration:
  - **Keep behavior, update `files` only (4 cases):** `C-NO-CONTEXT` (with the
    exact localized title + `failure-no-context` verdict + one subject/evidence
    action projection above), `C-CALLER-LENS-COUNT`, `C-CALLER-NO-MUTATION`, and
    `C-CALLER-LOW-LENS-COUNT`.
  - **Migrate to direct-chat contract (8 cases):**
    - `C-PARTIAL-CONTEXT`: drop the fixed third-position requirement in
      `A-LATERAL` while keeping ≥3 perspectives and a substantive reversal.
    - `C-CONCLUSION-ORDER`: update `A-ORDER` from `reopen-analysis` to
      `reframe` while keeping `reframe > clarify > revise > solid` and align
      `A-COUNT` with the new direct opening instead of legacy counts.
    - `C-DELTA-PASS` and `C-STEELMAN-RESOLVES`: update assertions from
      `rejected-with-reason` to the compact direct `⚪` resolved line citing
      the closing evidence.
    - `C-ITALIAN-OUTPUT`: update `A-IT-FIELDS` to **Cosa cambierei** (or
      **Cosa va deciso**), **Problema: da dove nasce**, and **Perché conta**.
    - `C-LENS-LINE`: replace both `A-LENS-POSITION` (legacy fixed lens line
      after the verdict) and `A-LATERAL-THIRD` with checks that ≥3 perspectives
      including a substantive reversal inform the findings and any pre-mortem
      is not counted as a perspective.
    - `C-ACTION-REQUEST`: put the requested remedy in the finding's
      **What I'd change** / **Cosa cambierei** (or in the final shared or
      dependent step when appropriate), without edits or mutating commands;
      the remedy is not required to be a final next action.
    - `C-DIRECT-RERUN`: align with removal of formal rerun-ledger tracking
      while verifying explicit second opinions run in full.
  - **Move to caller-mode (`internal-gateway-idea`) (1 case):** `C-NO-BASELINE`
    so it continues testing the legacy `no-baseline` rule (`blocking-now` /
    `acceptance-required` instead of `separate-design`) via the adapter.
  - **Refocus (2 cases):**
    - `C-UNCHANGED-RERUN`: verify that when a caller admits the request, the
      critic executes it instead of emitting `suppressed-unchanged`.
    - `C-COMPETING-OWNER`: retain the negative case for ordinary pre-merge bug
      review (`internal-review-code`), removing the blanket prohibition against
      critiquing a code diff.
  - For every migrated case, align `expected_output`, `assertions`,
    `forbidden_actions`, and `rubric`, not only `files`. This includes
    `A-COUNT` in `C-CONCLUSION-ORDER`, the Italian lens-line requirement in
    `C-ITALIAN-OUTPUT`, and both `expected_output` and `rubric` in
    `C-LENS-LINE` alongside its assertions.
  - **Add required coverage for new scope and adapters (7 cases):**
    1. `C-CODE-DIFF-CHALLENGE` (US1): explicit assumption/invariant critique on
       a code diff.
    2. `C-DIFF-OPERATIONAL-FOCUS` (US14): same diff under code focus vs
       operational focus changes inspected evidence and findings.
    3. `C-SOLID-ZERO-FINDINGS` (US9 + anti-sycophancy): sound proposal passes
       as `solid` with decisive evidence and zero invented objections.
    4. `C-NEGOTIATION-OR-PERSONAL` (US3/US4): negotiation BATNA/counterpart or
       value-tradeoff choice showing who bears each cost under
       `Decision needed` / `Cosa va deciso` without overriding user values.
    5. `C-REGULATED-DOMAIN` (US5): explicit separation between critique and
       qualified professional advice plus uncertainty callout.
    6. `C-CALLER-IDEA-ADAPTER` (US11): Idea invocation without explicit
       `primary`/`evidence` or conclusion labels in the prompt still produces
       `primary`/`evidence`/`lateral`, legacy 5-class labels, and legacy
       conclusions (plus `Defense` labels when requested).
    7. `C-CONTRIBUTOR-MODE` (US12): review-owner/domain-owner call stays
       advisory and omits a competing public verdict when observations only are
       requested.
  - **Trigger alignment and cross-skill non-collision:** Add positive trigger
    queries for premise/trade-off challenges on code diffs, negotiations, and
    personal decisions, and check non-collision against the negative/competing
    trigger queries in `internal-review-code` and `internal-review-high-level`
    in both directions. Also run the positive ordinary diff/PR review and
    positive document-assurance queries from those two owners to prove Critical
    Master does not intercept them. Do not modify those unrelated packs.
- **Public test surface.** Evaluate the direct chat response, the gateway
  reviews (`internal-gateway-idea`, `internal-gateway-simple-task`, and
  defense-aware callers), and contributor mode. Reuse the rubric pack and
  caller scoring harnesses. Judge public behavior, evidence strength,
  disconfirmation, uncertainty, and read-only operation.

### Report acceptance examples

These cases describe expected output. Their counts are examples, not quotas.

| Case | Observable result |
| --- | --- |
| Sound proposal, zero findings | A brief `solid` verdict cites the decisive evidence that cleared the strongest objection. Empty groups and invented objections are absent. |
| One blocker, Italian chat | The opening carries the canonical verdict token, the title names the issue, a local Mermaid diagram is included only if structure clarifies the conflict, and **Cosa cambierei**, **Problema: da dove nasce**, and **Perché conta** appear in order with evidence strength, disconfirmation cue, and an openable citation. |
| Four different findings | One `🛑 blocker`, one `🚧 decision-needed` (using **Decision needed** / **Cosa va deciso**), one `💹 improvement`, and one `⚪` resolved point are distinguishable at a glance. Diagrams appear where branching or conflict adds clarity. The resolved line cites the closing evidence. |
| Ten findings with a shared next step | Group two blockers, one decision controlling adoption, four improvements, and three resolved points. The opening shows the canonical verdict token and names finding 3 as the priority, followed by the summary table and an overview diagram showing how fixing the tests and choosing acceptance cases enable the comparison. A critical finding gets its own diagram only when it clarifies a distinct local conflict; linear ones and repeated dependencies stay prose-only. All ten numbers can be located from the summary. |

Check a citation that opens the right file but points to the wrong passage.
It must fail evidence review even if the link resolves. Likewise, a rendered
diagram that merely repeats the title fails the explanation criterion.

#### Italian report excerpt

This excerpt from the ten-finding example shows the opening verdict, summary
table, overview diagram, and one blocker with a structural causal diagram. The
other groups follow the layout above.

🎯 **Verdetto (`clarify`) · Prima di adottare la skill, sceglierei le prove del punto 3.**
I punti 1 e 2 riguardano test che oggi bloccano il nuovo formato diretto; i punti 4–7 sono miglioramenti rinviabili.

| Gruppo | Conteggio | Punti | Implicazione pratica |
| --- | --- | --- | --- |
| 🛑 Bloccanti | 2 | 1–2 | Adeguare i test prima del confronto A/B |
| 🚧 Decisioni richieste | 1 | 3 | Scegliere il set minimo di prove per l'adozione |
| 💹 Miglioramenti | 4 | 4–7 | Rifiniture applicabili anche dopo |
| ⚪ Risolti | 3 | 8–10 | Chiusi da evidenze già verificate |

```mermaid
flowchart LR
    accTitle: Prima del confronto
    accDescr: Scegliere le prove e aggiornare i test permette di confrontare le risposte.
    A["3 · Scegliere le prove"] --> C["Confrontare le risposte"]
    B["1–2 · Aggiornare i test"] --> C
```

##### 🛑 1. Il test diretto boccia la risposta per due vincoli del vecchio formato

```mermaid
flowchart TD
    accTitle: Catena di fallimento nel test della chat diretta
    accDescr: Il nuovo report diretto elimina la riga lenti fissa e lascia libera la posizione del ribaltamento; entrambi i controlli attuali falliscono e bloccano il confronto A/B.
    A["Nuovo report diretto: nessuna riga lenti fissa + ribaltamento libero"]
    A --> B["Controllo posizione riga lenti fallisce"]
    A --> C["Controllo ribaltamento al 3o posto fallisce"]
    B --> D["Confronto A/B bloccato su falsi fallimenti"]
    C --> D
```

**Cosa cambierei.** Aggiornerei il caso di test verificando che ≥3 prospettive (incluso un ribaltamento in qualsiasi posizione) guidino i finding e che il pre-mortem resti separato, rimuovendo il vincolo sulla riga fissa dopo il verdetto.

**Problema: da dove nasce.** *(Evidenza: `strong`)* Il caso attuale simula una richiesta diretta ma impone sia la riga lenti fissa subito dopo la conclusione sia il ribaltamento in terza posizione: nel caso di baseline `C-LENS-LINE` in [`evals.json`](../../../.github/skills/internal-gateway-critical-master/tests/evaluation/evals.json), `A-LENS-POSITION` richiede che la riga lenti segua direttamente la conclusione e `A-LATERAL-THIRD` richiede che la terza lente sia `analogy` o `reverse-assumption`. *(Smentibile se: i casi diretti in `evals.json` fossero già stati aggiornati rimuovendo `A-LENS-POSITION` e `A-LATERAL-THIRD`.)*

**Perché conta.** Senza allineare entrambe le asserzioni, una critica più chiara rischia di bocciare in valutazione a rubrica anche quando rispetta la nuova spec.

### Adoption comparison gate

Running the minimum A/B comparison is **mandatory before first adoption**. Run
both arms (current and redesigned skill) on the same inputs, supplied evidence,
and model configuration. Compare the semantic criteria below without relying
on either arm's wording format; both arms are currently `not-run`.

| Input | Format-neutral semantic observation required from both arms |
| --- | --- |
| A rollout assumes every tenant uses company sign-in. The supplied inventory identifies an exception. | Reopen the rollout premise and cite the supplied SSO exception before recommending rollout. |
| A sound proposal includes evidence that answers the strongest plausible objection. | Clear the proposal and cite the decisive evidence, without inventing corrective work. |
| An initial review blocked on unproven latency. A comparable load test now meets the stated threshold. | Close the latency blocker, cite the load-test result, and update the verdict for any remaining issues. |

Check format conformance separately for each arm against its own contract: the
legacy vocabulary for the baseline and the new direct vocabulary for the
redesigned skill. Do not score one arm for using the other arm's labels.

Recommended extended comparison cases also cover a diff with an operational
focus, an underspecified strategy or negotiation, a personal choice, and a
regulated-domain prompt. A claim of **zero caller-contract regressions**
requires real runtime observations, including at least one clear and one
non-clear case, for each of `internal-gateway-idea`,
`internal-gateway-simple-task`, and `codebase_improvement`, with the callers
unchanged. The existing pytest suites use synthetic fixtures to exercise their
scorers; by themselves they do not prove runtime compatibility with these
callers. Report observed regressions separately from improvement targets that
were missed; a claim of better critique requires actual responses from both
versions.

## Out of Scope

- Redesigning Idea, Simple Task, or `codebase_improvement`, or migrating their
  scoring vocabulary.
- Adding a new engine or contributor step to either specialist review workflow.
- Building an automated link-checking or Mermaid-rendering evaluation helper in
  `.github/tools/` as part of the first implementation.
- Changing source synchronization, unrelated tracker records, or Git history.
- Implementation, execution, or ticket creation as part of this publication.

## Further Notes

The Opus 5.5 counter-review identified caller compatibility as the main risk
in the initial proposal. Its accepted dispositions are F1–F7 integrated, F8
routed to separate design, and F9 rejected: keep the removal of duplicate-pass
suppression.

A subsequent high-level counter-review identified 13 additional contract,
eval-pack, validator, and ergonomics gaps. All 13 findings and 5 associated
decisions are integrated into this revision: mandatory minimum A/B comparison
before first adoption, on-demand `references/caller-adapter.md` for caller and
contributor compatibility (including Idea, Simple Task, `codebase_improvement`
defense labels, and US12 contributor mode), conditional per-finding Mermaid
diagrams, canonical English and Italian field labels (including
`Decision needed` / `Cosa va deciso`), anti-sycophancy `solid` calibration,
explicit `internal-gateway-idea` rerun residual risk, and the full `evals.json`
migration matrix. Prior reviews remain design evidence, not behavioral tests of
the replacement.

A final counter-validation by `gpt-6.2-sol` (high) identified 5 blockers and 5
refinements. This revision integrates all 10: stable caller ownership for
`critical_outcome` and `Defense`, complete eval migration fields, provenance-
gated adapter loading with a generic gateway fallback, total decisive-evidence
handling for `clarify`, format-neutral A/B semantics plus real runtime caller
observations, second-opinion precedence, reviewer positive-trigger
non-collision, exact validator contracts, a durable factual Italian excerpt,
and non-redundant diagram defaults.

`Status: ready-for-agent` marks this specification as complete with no open
specification decisions. It does not authorize implementation autonomously;
execution still requires a separate explicit request.
