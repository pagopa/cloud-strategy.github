---
status: proposed
---

# Section Map

This map gives the proposed change for each section of the
[AI-DLC source](../../sources/2026-12-31-ai-dlc-space-manual-start.md). The
[roadmap](spec.md) owns the phases, decisions, and exit checks.

- **Skills** and **AGENTS.md** list changes to prose.
- **Control** lists what moves outside prose, to code, a tool, or CI.
- `None` means that the section needs no change in that column.
- Each row that removes prose from a skill, or makes a skill name a verification,
  depends on open decisions D15 and D16. The phase says when the work can start, not
  when the prose can go.
- The [setup skill](setup-skill.md) and the [plan for the skills](skills-split.md) own
  the design. This map only shows that no source section is lost.

## Method And Review Preparation

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| Mandato operativo | Gateways start from a real recurring task and stop on a missing prerequisite, used attempts, or contradictory evidence | Same stop list as 8.4 | None | P2 |
| Quando il primo flusso è pronto | None | None | Test for each flow: a colleague starts it without the chat, checks a valid case, finds a defect, and stops when data is missing | P2 |
| Metodo AI-DLC | Keep the gateways as the path from idea to evidence. Remove approvals between their steps | State the working model in one sentence: one request, one final review | None | P2 |
| Evidenze per il workshop | None. This section supports the talk | None | None | - |
| Don't automate a bad loop | None | Allow fewer questions only where a control exists | Verify command and required checks before any policy change | P1 |
| Skill facoltative per il lavoro ripetuto | `internal-copilot-audit` reports purpose, trigger, owner, and overlap for each skill | None | Catalog check fails on a missing owner or eval pack | P3 |
| I 24 principi di pstack | Skills keep only the detailed method. Extend an owner for a real gap. Do not add 24 skills | One short rule for each of the 24, in [our own words](agents-analysis.md#size-and-grouping) | `encode-lessons-in-structure` becomes the P5 rule: use the structural fix alone | P3 |
| Software Factory ad avvio manuale e definizione di Pocock | None | Name who starts the work and who accepts it | Required checks separate "ready" from "accepted" | P1 |

## Act I: Awareness

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 1.1 La mia esperienza | None | None | Baseline measures how long trust takes, not only output speed | P0 |
| 1.2 Quattro situazioni familiari | Covered by the rows for 3.2, 4.2, 6.3, and 7.3 | None | None | - |
| 1.3 La velocità che misuriamo | None | None | Record time to acceptance | P0 |
| 1.4 Dove si sposta il nostro lavoro | None | None | Pull request size check, because review is the bottleneck | P1 |
| 1.5 Quando sembra che tutto funzioni | `internal-tdd` asks for the case that would prove the claim wrong | None | None | P2 |
| 2.1 Il problema che non avevamo visto | `internal-debugging` already asks for reproduction first. Keep it | None | None | - |
| 2.2 Guardiamo l'intero ciclo di sviluppo | None | None | None. Context only | - |
| 2.3 AI-DLC e le tre fasi di AWS | None. Do not add phase-specific skills | None | None | - |
| 2.4 Cinque capacità che possiamo allenare | Use the five capabilities as the headings of this map, not as skills | None | None | - |
| 2.5 Il primo flusso della Software Factory | None | None | Phase order: prove, repeat, then decide on triggers | P6 |

## Analysis

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 3.1 Comprendere prima di implementare | `internal-gateway-writing-plans` records each ambiguous term with one valid and one excluded case | None | Terms stay in the subdomain glossary | P2 |
| 3.2 Utilizzare l'AI per migliorare il nostro ragionamento | Keep `grill-me` as the only interview. Let `internal-gateway-critical-master` run without a user answer for each finding. Use `internal-to-spec-html` for the navigable spec | Remove interview instructions that the skill already owns | None. This is judgment | P2 |
| 3.3 Portare l'analisi nel team | None | Point to ADRs for lasting decisions | Existing knowledge check | P2 |
| 3.4 Dall'idea all'implementazione | `internal-gateway-writing-plans` requires vertical slices, each with its own proof and a small pull request | None | Pull request size check | P2 |
| 3.5 Quanto approfondire | Replace the long simple-task brief with a short one scaled by risk | Replace several proportionality paragraphs with one table: risk, depth, evidence | None. This is judgment | P2 |

## Preparation

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 4.1 Immaginiamo l'arrivo di un nuovo collega | None | Name three things: where decisions are, one example change, the verify command | Clean-checkout CI job that runs only the verify command | P1 |
| 4.2 Context Engineering | Reduce fixed description cost by retiring overlapping skills | Keep navigation, boundaries, and stop list. Move procedures to skills | Token-risk check fails above an agreed budget | P3 |
| 4.3 Il codice fa da esempio | Setup skill audits duplicate and conflicting examples | None | Dead-code check. Remove duplicate Ruff, ShellCheck, and actionlint wiring | P1 |
| 4.3 Deep Modules | `mattpocock-codebase-design` stays the owner of design judgment | None | Complexity ratchet for new functions | P3 |
| 4.3 Confini e progettazione delle API | Language skills keep how to choose a boundary, not how to check it | None | Import-boundary rules and a type checker, from the recipe of each detected stack | P1 |
| 4.4 Istruzioni, strumenti e competenze | New `internal-ai-factory-gatekeeper`. `internal-v2-knowledge` stays the owner of docs | One line for each layer: guidance here, procedure in skills, checks in the verify command | Verify command | P1 |
| 4.5 Developer Experience e Agent Experience | None | Same command for people and agents | Same command in CI | P1 |

## Reliability

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 5.1 Quando un test verde inganna | `internal-tdd` asks which defect would leave the test green | None | Mutation testing on small critical modules, first the sync contract. Advisory at the start | P3 |
| 5.2 Progettare la verifica insieme alla soluzione | Keep `internal-tdd`. Remove copies of its rules from other skills | Keep one line: a bug fix starts with a failing test | Fast scope of the verify command | P2 |
| 5.3 Introdurre controlli deterministici | The setup skill owns this section. Language skills lose the rules that a tool now checks | Replace tool rules with the verify command | Types, lint, boundaries, dead code, action pinning, Dockerfile, shell, and YAML checks. Tools come from the recipe of each stack. Each control has a bad case, a valid case, and a ratchet | P1 |
| 5.4 Provare il prodotto in esecuzione | Setup skill adds a Feature Map template only to repositories with a user-facing product | None | Here: recorded sync and install runs in a temporary repository | P4 |
| 5.5 Esplorare proprietà e stati | `internal-tdd` selects property or state tests when the input space justifies them | None | Property tests for the sync plan: apply twice gives no second change | P3 |
| 5.6 Fuzzing | None | None | Not assessed. Consider it for programs that read external input | - |
| 5.6 Verifica formale | None now | None | None now. Depends on D13. Reopen when a consumer has a critical concurrent rule | - |
| 5.7 Torniamo al CSV con 50 operazioni su 347 | Use the CSV case as an eval for `internal-tdd`: a plausible test that misses page two | None | Eval case with an independent expected result | P3 |
| 5.7 Il caso reale dei 284 test | Final evidence states whether the real application ran | None | Verify command fails on a skipped tool | P1 |
| 5.8 Dopo il merge | `internal-devops-core-principles` stays the owner of rollout judgment | State that a local proof is not a production proof | For Terraform: native validation, preconditions, and `check` blocks | P4 |

## Collaboration

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 6.1 Il problema della conoscenza rimasta nella chat | Gateways write decisions to the spec or pull request, not only to chat | Require it in one line | Existing knowledge check | P2 |
| 6.2 Ripensare la comunicazione con l'AI | One shared final format: observed, assumed, decided, needs you | Replace the response section with this format | None | P2 |
| 6.3 Ripensare la Pull Request | `internal-github-pr` builds the evidence. `internal-review-code` runs the technical and the functional reading before the user sees the result | Final review is the only planned human check | Pull request size check. Check for required evidence headings | P2 |
| 6.4 Una possibile review HTML navigabile | Try `internal-to-spec-html` on one large change. Keep it only if review time drops | None | None | P6 |
| 6.5 Rendere il lavoro riprendibile | `internal-gateway-execute-plans` records the last verified revision and the next step | Keep the resume prompt rule | Test: a new session resumes from the files alone | P2 |

## Continuous Improvement

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 7.1 Osservare i nostri interventi ricorrenti | Use `mattpocock-retro` on request, with `local-copilot-log-analyzer` for evidence | None | Count of repeated corrections by type | P5 |
| 7.2 Trasformare le correzioni in miglioramenti strutturali | `internal-lesson-codification` tries a control first, a test second, and prose last | State that order in one line | Drain `LESSONS_LEARNED.md`. Stop using it as a permanent list | P5 |
| 7.3 Progettare una skill che valga la pena mantenere | `internal-skill-creator` first asks whether a tool can own the rule. It requires stop conditions and returned evidence | None | Existing skill validator, called by the verify command | P3 |
| 7.3 Anatomia di una skill di verifica | Setup skill provides the Feature Map and data-preparation templates | None | Stable setup steps become scripts | P4 |
| 7.4 Verificare che stiamo realmente migliorando | `internal-skill-tester` runs with and without one instruction, with blind grading | Run the same deletion test on each `AGENTS.md` rule | Eval pack required for each internal skill | P3 |

## Toward A Factory

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 8.1 La scheda con cui avviare un compito | Gateways use one task card: who starts it, expected result, limits, prerequisites, proof, stop, delivery | None | None. This is a format, not a check | P2 |
| 8.2 Un solo agente, dalla richiesta alla verifica | One primary owner. Economy agents only for bounded work with a check | Keep the single-owner rule | None | P2 |
| 8.3 Inner Loop | Gateways repeat change and verify until green, a retry limit, or a stop case | State the loop in one line | Fast verify scope. Isolated worktree. No network in unit tests | P1 |
| 8.3 Outer Loop | None now. The user selects the work | None | None now | P6 |
| 8.4 Autonomia progressiva | One shared stop list, used by all gateways | Own the stop list here | Permissions and required checks enforce the hard stops | P2 |
| 8.5 Misurare il beneficio e il costo | `local-copilot-log-analyzer` supplies tokens and attempts | None | One table with the same fields before and after | P0 |

## First Experiments

| Source section | Skills | AGENTS.md | Control | Phase |
| --- | --- | --- | --- | --- |
| 9.1 Torniamo ai problemi iniziali | None | None | None. Summary only | - |
| 9.2 Proponiamo tre esperimenti | Start with experiment 2: one recurring error becomes a control | None | First control through the setup skill, with its bad and valid case | P1 |
| 9.3 Il criterio per giudicare il metodo | None | None | Ask at each phase exit: is the next task easier for someone else | P6 |
| Domande e note per il relatore | None. Talk material | None | None | - |
