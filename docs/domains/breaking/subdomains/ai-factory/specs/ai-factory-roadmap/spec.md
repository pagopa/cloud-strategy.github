---
status: proposed
---

# Pre-Factory Roadmap

This spec turns the [AI-DLC source](../../sources/2026-12-31-ai-dlc-space-manual-start.md)
into work on this repository. The [section map](section-map.md) lists the
proposed change for each source section. Nothing here is approved until its
row in [Decisions](#decisions) says `accepted`.

## Creator plan

The [confirmed Creator plan](creator-plan.md) records Q1–Q22, the final names, the local command,
the independent workflow and the remaining acceptance checks. It supersedes
earlier setup and CI proposals for this work. D4 remains open.

## Current Stage

The work is in analysis. The user confirmed this on 2026-12-31.

- The purpose is to understand what must change and why, in the skills and in
  `AGENTS.md`. [Current Work](../../NOW.md) gives the order.
- Do not start a phase or create a skill. The user allows trials of the controls only in
  the `anti-slop-checks` branches of `cloud-strategy-finops` and
  `eng-aws-authorization-v2`. See the [results](rules-to-config.md#trial-results). In this
  repository, the user approved only the changes of D29, the correction in D30, the hook of D33
  with its `SKIP` entry in CI, and the change to `local-sync-repos` in D40.
- The analysis ends only when the user says so.

| Analysis step | State |
| --- | --- |
| [AGENTS.md rules and pstack principles](agents-analysis.md) | Form and size are accepted. The [short draft](agents-draft-short.md) waits for the user's review |
| [Setup skill](setup-skill.md), [plan for the skills](skills-split.md), [rules to move](rules-to-config.md) | In progress. All are proposals. The configuration of the checks comes first (D18) |
| Internal skills, gateways first | Not started |
| Imported skills | Not started |
| Controls for each stack | Static checks: first [trial](rules-to-config.md#trial-results) done for Python, Bash, TypeScript, Bun, and Terraform, committed in both branches. Our own pieces are prototypes, not in the branches. D7 and D23 are not fully applied. CI: not started |
| [Catalog of rules](rules-to-config.md#rules-selected-from-the-internet) (D24 to D42) | Python and Bash: accepted and [applied here](rules-to-config.md#applied-here), with the pre-commit hook of D33. Node.js and TypeScript: [applied in finops](rules-to-config.md#applied-in-finops) without a commit, with the pre-commit hooks (D32). Bun: waits for a repository with Bun code. GitHub Actions, Terraform, Markdown, JSON, and YAML: accepted (D38, D39, D42) and [applied in the trial branches](rules-to-config.md#applied-in-eng-aws-and-finops) without a commit. Dockerfile: [proposed](rules-to-config.md#dockerfile-rules-proposed), not accepted. Java and Go: first proposal done, its corrections are not applied. The full official lists for Python and Bash: [proposed](rules-to-config.md#python-and-bash-rules-proposed), not accepted. The product does not exist yet. The [corrections](rules-to-config.md#corrections-in-the-anti-slop-fixes-worktrees) in finops and `eng-aws` are done in worktrees, without a commit |

### How The User Works In This Analysis

- Write to the user in Italian, with short sentences and simple words. Lead with
  the result. Do not mix many numbers.
- Discuss decisions with `/grill-me`: number the questions, give one
  recommendation for each, and wait. A missing answer is not consent.
- State the size of a change to `AGENTS.md` as a multiple of the current file, not
  only as credits.
- Use economy models for tests and bounded work.
- Test a claim about agent behavior before a rule depends on it.
- Do not commit unless the user asks.

## Goal

The purpose is to put in place the whole stack of Lauren Tan, to prevent AI slop. The
[anti-slop stack](../../guides/anti-slop-stack.md) records the user's intent and each
piece.

The user gives a task, and the agent returns one result that the user can trust
and check once, at the end.

- The user reviews the final result. The user does not check steps in between.
- The user still starts every task. Event triggers are out of scope.
- The user still approves the merge and the release.

## Requirements

The user set this requirement on 2026-12-31. It is `accepted`.

- The setup must work in every repository, not only in this one.
- It must support Python, Node.js, Bun, Bash, and Java. The list is open: a new
  technology is a new recipe, not a change to the core.
- It must support a repository that mixes several technologies.

## Principle

A rule with one correct outcome belongs in the code or in a tool. A rule that needs
judgment belongs in a skill. The final review covers only what neither can decide. The
[core idea](../../guides/anti-slop-stack.md#the-core-idea) explains the layers.

Do not remove an intermediate check until a control or a recorded proof covers
the same failure. Otherwise the roadmap automates a bad loop.

## Baseline

Measured on 2026-12-31 at commit `d815023`.

| Fact | Value | Effect |
| --- | --- | --- |
| Rules on `main` | No branch protection. One ruleset, disabled, with no target branch and no required checks | A red check does not block a merge |
| Largest recent pull requests | #91: 1,223 files. #90: 390. #99: 306 | One final review is not realistic |
| Command equal to CI | None. `make all` covers part of it | The agent cannot prove "done" locally |
| Skill that installs controls in a repository | None | Each repository depends on prose |
| Skills in the catalog | 129, with about 7.8k tokens of descriptions | Fixed cost in each session |
| Internal skills without an eval pack | 14 of 54 | No evidence that the prose works |
| Local feedback time | Lint 3.4 s, catalog check 2.4 s, tests 33 s | A fast loop already exists |
| Types on 73 owned Python source files | 3 pyright errors, no type checker configured | Low cost to adopt |
| Complexity on the same files | 70 Ruff `C901` findings | Needs a ratchet, not a full cleanup |
| Dead code on the same files | 0 vulture findings at 80% confidence | Low cost to adopt |
| Stacks in the local clones | Most infrastructure repositories mix Terraform, Bash, and Python. Java uses Maven and Gradle. Node.js uses pnpm, Yarn, and npm | One repository needs several recipes together |
| ShellCheck severity | Pre-commit uses `--severity=warning`. CI uses the default. An unquoted variable (SC2086) passes the first and fails the second | The local result differs from CI |
| Ruff coverage | Neither pre-commit nor CI runs Ruff on the scripts inside internal and local skills | Part of our Python has no lint |
| Ruff rules here | `E4`, `E7`, `E9`, `F`, and `I` | Only basic errors are found |
| Python configuration in the other governance clones | None has a `pyproject.toml` at the root. The pre-commit files differ between clones | Each repository gives a different answer |
| Bun in the local clones | No lockfile, script, workflow, or Dockerfile uses it | Only a fixture can prove the Bun recipe now |

## Target Design

The design has three parts:

- The [setup skill](setup-skill.md) installs and proves the controls. It owns the modes,
  the recipes, the verify command, and the control record.
- The [plan for the skills](skills-split.md) says how the prose becomes smaller.
- Root policy, gateways, and final evidence are below.

### Root policy and gateways

`AGENTS.md` keeps boundaries, the stop conditions, the verify command, and
navigation. `local-sync-repos` copies `AGENTS.md` to other repositories. Its text
must therefore stay valid before the setup skill has run there: use the verify
command if it exists, otherwise use the closest check and report the gap.

The gateways use one shared stop list. For other choices, the agent
decides, continues, and records the choice in the final evidence.

### Final evidence

The pull request opens with the decision requested from the user. It then lists
each requirement with its proof, the choices made without asking, the checks
that did not run, and the remaining risk.

## Phases

This is a draft. No phase starts during the [current stage](#current-stage).
Each phase is one or more small pull requests. A phase starts only when the
phase before it meets its exit check.

| Phase | Work | Exit check |
| --- | --- | --- |
| P0. Baseline | Choose three comparable past tasks. Record human interventions, time to acceptance, and tokens | A table with three complete rows |
| P1. Setup skill | Create the core with `audit`, `apply`, and `prove`. Add one recipe per pull request: Python, Bash, Node.js, Bun, Java with Maven and Gradle, Terraform. Use it here to install the verify command and the required checks on `main` | `prove` passes on one fixture per recipe and on one mixed fixture. Here, a pull request with a deliberate violation cannot merge, and the verify command and CI give the same result |
| P2. Final-only policy | Rewrite `AGENTS.md` and the gateways around one stop list. Add the final evidence format | The P0 tasks run again with no mid-task question outside the stop list and no lost check |
| P3. Less prose | Classify the rules of each skill. Remove a rule only when the condition in D16 is true. Run deletion tests. Retire overlapping skills | Each removed rule names its control or its deletion-test result. The fixed token cost is lower |
| P4. Real repositories | Run the setup skill in one repository for each stack group, then in one that mixes them | `prove` passes in each one with no change to the core. The Bun recipe stays marked `fixture-only` until a real repository uses it |
| P5. Learning loop | Turn each repeated correction into a control, a test, or a skill change. Drain `LESSONS_LEARNED.md` | Each pending lesson has a control, an owner, or a recorded removal |
| P6. Autonomy decision | Compare results with P0. Decide which task types may later start from an event | A recorded user decision for each task type |

P1 comes before P2 because P2 removes human checks. The controls from P1 must
exist first. One exception applies: P2 may start when the core and the Python
and Bash recipes work here, because this repository needs only those two. The
other recipes continue in parallel.

P3 and P4 overlap. With the current recommendation for D16, a rule leaves a skill only
after its control runs in each repository that uses the language. So P3 can classify
early, but it can remove prose for a language only after P4 covers that language.

### P0 Baseline And Overlapping Skills

Three skill corrections of 22 and 23 December 2026 are the baseline. They had the same
user, model, and starting commit (`b6e4ab8`).

| Task | Messages from the user | Decisions of the user | First request to last delivery | First request to acceptance | Tokens in / out | AI credits |
| --- | --- | --- | --- | --- | --- | --- |
| Bash skills | 7 | 8 | 14h20m | 15h44m | 38.9M / 0.73M | 2,788.5 |
| Gateways | 5 | 7 | 37m | 15h43m | 30.7M / 0.73M | 1,449.2 |
| Terraform skills | 7 | 12 | 5h51m | 15h42m | 50.9M / 0.70M | 4,012.0 |

- **Compare interventions, last delivery, and credits.** One message accepted all three tasks
  after the night, so the time to acceptance does not separate them.
- **Limits:** the three tasks are of one type and from one day. Some tests used an external
  account, whose cost is missing. The baseline says nothing about application code.

For D8, 71 imported skills were compared with the repository-owned skills. Of 33 overlapping
pairs, 20 have a clear division and 13 need a comparison. No case shows a worse result, so the
list retires nothing. Compare these first:

1. `superpowers-systematic-debugging` with `internal-debugging`. The steps are the same and the
   rule about hypotheses is the opposite. In 18 neutral runs that loaded a debugging skill, 7
   chose the internal one.
2. `mattpocock-code-review` with `internal-review-code`. One real session loaded both.
3. `superpowers-using-superpowers` with `AGENTS.md`.
4. `awesome-copilot-agentic-eval` with `internal-skill-tester`.
5. `anthropic-frontend-design` and `vercel-web-design-guidelines` with `pbakaus-impeccable`.

`mattpocock-resolving-merge-conflicts` has a folder but is missing from `managed-resources.yaml`.

## Decisions

`open` waits for an answer. `reopened` was accepted, and the user wants to discuss
it again. `deferred` waits for the end of the analysis. The
user deferred D6. The agent deferred the other operational rows, because they
matter only when work starts.

On 2026-12-31 the user answered the first round with D18: the stack that verifies comes
first, and the text of the skills comes later. The user then accepted D19 and chose the
repositories for the trials. D7 and D20 to D23 are accepted too. D4 comes with CI.
Later the same day the user accepted D11 to D17.

| ID | Decision | Recommendation | Status |
| --- | --- | --- | --- |
| D1 | When may the agent stop before the final review? | Six cases: ambiguous requirement with different results, simpler design than the one requested, public contract change that was not requested, destructive or external action, protected skill, contradictory or missing evidence | accepted |
| D2 | May the agent commit, push its own branch, and open the pull request? | Yes, when the user starts an execution task. Never merge | deferred |
| D3 | How large may a pull request be? | About 500 hand-written changed lines. Larger work is split. Generated and imported files go in separate pull requests | deferred |
| D4 | Must `main` require green checks? | Yes: a pull request plus `code-analysis` and `pre-commit` | open |
| D5 | Is the setup skill new, or part of `local-sync-repos`? | New and generic. `local-sync-repos` keeps the shared files | deferred |
| D6 | Which real repositories come first? | This repository, one Terraform repository with Bash and Python, one Java, one Node.js, then one that mixes all of them | deferred by the user |
| D7 | How are existing violations handled? | Compare each occurrence with the base branch, not the total: if A and B become B and C, C fails. Keep no list of old errors. See the [analysis](rules-to-config.md#existing-violations) | accepted on 2026-12-31 |
| D8 | May overlapping imported skills be retired? | Yes, after one approval of an exact list with evidence. The [first list](#p0-baseline-and-overlapping-skills) proposes no retirement | deferred |
| D9 | Does this subdomain own the roadmap? | Yes. Widen its scope text, which now covers only incompatible changes | deferred |
| D10 | May the source document be public? | Yes, in the current form without third-party files | deferred |
| D11 | What is the verify command in every repository? | `./verify-ai-factory.sh` delegates to Python. It defaults to `--complete` and supports `--fast`, `--only` and `--list`. See the [updated command](creator-plan.md#local-verification) | accepted on 2026-12-31, updated on 2027-01-02 |
| D12 | What happens when a repository already has a tool for a layer? | Keep it. Use the recipe default only for a missing layer | accepted on 2026-12-31 |
| D13 | What does "the whole stack" mean for one repository? | Assess all seven families. Install a piece, or record why it does not apply. Use formal methods only for concurrent or complex states | accepted on 2026-12-31. Bash tests are written in Python, without Bats |
| D14 | What does the setup skill do for each family? | It installs static analysis, the test runner, and the feedback loop. It only reports on codebase shape, runtime, and formal methods | accepted on 2026-12-31 |
| D15 | What may a skill say about verification, if it must not know the controls? | It says which proof the work needs. It names no tool, hook, or CI job. It may name a tool that is the subject of the work, such as the Terraform CLI. No new line in `AGENTS.md`: it already asks for the closest check | accepted on 2026-12-31 |
| D16 | When may a rule leave a skill? | When its control passes on one bad and one valid case, and runs in each repository that uses that language. Work on one language at a time. Split a mixed rule: the measurable part goes to the tool | accepted on 2026-12-31 |
| D17 | What does the global part of the setup do? | It only installs tools on the computer. Rules, versions, and hooks stay in each repository, and CI repeats them | accepted on 2026-12-31 |
| D18 | What do we build first? | The user's decision: configure the static analysis checks first (pre-commit, tool rules, policies), then CI for verification (test tools with the expected rules). No skill about verification | accepted |
| D19 | Where do the rules live: in the setup skill, or also in pre-commit? | Both, with separate roles. The rules live in the native configuration of each repository. Pre-commit and CI run them. The setup skill installs and proves them. See the [rules to move](rules-to-config.md) | accepted |
| D20 | Do limits on size and complexity block a change? | No. The tool reports them and does not block | accepted on 2026-12-31 |
| D21 | Which order do the arguments of a Terraform variable follow? | `type`, then `description`, as in `internal-tf` | accepted on 2026-12-31 |
| D22 | Do we build our own tool next to the existing tools? | Yes: one Python product, only for checks that existing tools cannot do. It does not reinvent a rule that a tool already has: a check enters only with proof that no tool covers it. It uses ast-grep as its engine. If few checks remain when the catalog is complete, keep the small scripts instead. This replaces the first answer, "no single tool" | accepted on 2026-12-31, revised by the user the same day |
| D23 | How does a project declare its contexts? | In the configuration of the tool of each language, without a new format. Start with one allowed and one forbidden dependency. A file in no context fails. See the [analysis](rules-to-config.md#code-organized-in-contexts) | accepted on 2026-12-31 |
| D24 | What happens to rules that need judgment? | The catalog lists them as not verifiable by a program, with the person or skill that checks them. They never count as covered, and they stay out of the product | accepted on 2026-12-31 |
| D25 | Which languages does the catalog of rules cover? | Python, Bash, TypeScript and Node.js, Bun, Terraform, Java, Go, GitHub Actions, and Dockerfile. Start with Python and Bash. Kubernetes, Azure DevOps, and Makefile come later. Markdown, JSON, and YAML were later too, until D41 | accepted on 2026-12-31, revised by D41 |
| D26 | When is the catalog complete? | When each rule in three sources has a row and a verifier, or a reason for rejection: our skills with the imported ones, the official rule lists of the chosen tools, and the most recognized guide of each language. Record the date and version of each source | accepted on 2026-12-31 |
| D27 | Where is the product installed first? | In this repository, which has much Bash and Python | accepted on 2026-12-31 |
| D28 | Where does the product live? | In an internal skill, so that the user can install it in every repository. D31 decides which one | accepted on 2026-12-31 |
| D29 | What do we change in this repository first? | Close the coverage gaps of Ruff, ShellCheck, and pytest, and correct the findings. The change to the shared pre-commit file waits: it breaks the CI of other repositories | accepted on 2026-12-31, applied in part |
| D30 | Which checks does the product start with? | Three only: each tool read every file, an executable script without a `set` line, a suppression without a reason. The defect in `internal-terraform-import` is corrected as a separate task | accepted on 2026-12-31 |
| D31 | One skill or two? | One: the [setup skill](setup-skill.md), with the working name `internal-repo-controls`. It installs the configuration of the tools and copies the product into the repository, because pre-commit and CI must run without an agent. Creating it still needs an explicit yes | accepted on 2026-12-31 |
| D32 | Do we adopt the Node.js, TypeScript, and Bun selection? | Yes. Apply it in the finops trial branch, configuration only. Allow the npm install script of `esbuild` and deny the script of `fsevents`. Correct the finops defects as separate work. Later the same day the user accepted the wider hooks, the two Oxlint exceptions, and the latest LTS of Node.js as the minimum. Python stays at the version in `.python-version` | accepted on 2026-12-31, applied in the finops worktree without a commit |
| D33 | How does this repository get the strict check at commit? | Add one hook to the shared pre-commit file. It runs the static checks of `validate-code.sh` only where that script exists, so the other repositories do not change. First verify that no other repository has a script with that name | accepted on 2026-12-31, after D40. The hook `static-checks` is in commit `6b98ad6`. CI skips it, because its image does not have the tools: the user accepted this on 2026-12-31. The change to `_pre-commit.yml` is in commit `4052d8d`. Both are on the remote branch. CI has not tested them: it starts only with a pull request |
| D34 | What does `apply` do with files that already exist? | It adds only what is missing. For existing rules it stops, shows the differences, and does not overwrite. The first version does not change the pre-commit file: it reports the missing hooks. The owner of that file is decided with D33 | accepted on 2026-12-31 |
| D35 | How does the skill choose the controls? | It [analyzes the code](setup-skill.md#how-the-skill-chooses-the-controls) and separates what is always installed from what is specific to one repository. The first version covers the other languages too, not only Python, Bash, and Node.js | accepted on 2026-12-31 |
| D36 | What are the name and the place of the product and of the skill? | The [Creator plan](creator-plan.md#architecture) updates the names to `verify-ai-factory` and `internal-ai-factory-creator`. Each repository owns its Python package `verify_ai_factory` | accepted on 2026-12-31, updated on 2027-01-02 |
| D37 | What does the skill do, and what do the tools do? | The skill does only the setup: the controls, the configuration files, CI, and the pre-commit triggers. The tools, pre-commit, and CI do the checks. CI runs in parallel, to be as fast as possible. Pre-commit has triggers only for the technologies that the repository uses. Controls that are always installed, or that depend on the language, need no approval. Controls specific to one repository are proposed with evidence and wait for a yes. The first version waits for GitHub Actions, Terraform, Dockerfile, Java, and Go, in this order, but not for Bun | accepted on 2026-12-31 |
| D38 | Which GitHub Actions rules block? | The [selection](rules-to-config.md#github-actions-rules-proposed): actionlint, zizmor from medium confidence, and a time limit for each job | accepted on 2026-12-31 |
| D39 | Which Terraform rules block? | The [selection](rules-to-config.md#terraform-rules-proposed): format, `validate`, TFLint with the plugins of the clouds in use, and 19 Checkov rules. The other Checkov rules only report | accepted on 2026-12-31 |
| D40 | Who owns the pre-commit file? | The setup skill, because D37 gives it the triggers. `local-sync-repos` no longer copies `.pre-commit-config.yaml` and `_pre-commit.yml` to any repository. The user asked for this change now, before the setup skill exists. Until then each repository keeps its own copy. This replaces the pre-commit part of D34 | accepted on 2026-12-31, applied in commit `6b98ad6` |
| D41 | Are Markdown, JSON, and YAML languages of the catalog? | Yes. Each one has its own suite of checks, like the other languages, in the first version. This changes the last part of D25 | accepted on 2026-12-31 |
| D42 | Which Markdown, JSON, and YAML rules block? | The [selection](rules-to-config.md#markdown-json-and-yaml-rules-proposed): broken tables, broken local links, syntax, duplicate keys, our own schemas, and YAML values that change meaning. No style rules | accepted on 2026-12-31 |

## Out Of Scope

- Event triggers, scheduled agents, and automatic merge.
- Formal methods. No current risk in this repository justifies them. D13 can change
  this for other repositories.
- Import of the 24 pstack principles as separate skills. The
  [principles guide](../../guides/agents-md-principles.md) keeps the reference.

## Resume In Another Chat

Paste this prompt:

```text
Riprendi il subdomain ai-factory in pagopa/cloud-strategy.github, branch
ai-factory-alpha-version: linee L1, L3, L4 e L6. Lavora in parallelo: tu coordini, gli agenti
eseguono, i giudici contestano. L2, L5, L7 e L8 sono finite: non rifarle.

Scopo: lo stack anti-slop di Lauren Tan come strumenti che verificano: pre-commit,
configurazione dei tool, policy, poi CI. Non voglio una skill che parla di verifica. Il mio
intento è già scritto: non chiedermelo di nuovo.

S = ~/.copilot/session-state/91ec0015-38bc-4abe-aa43-96ce9437543a/files
D = docs/domains/breaking/subdomains/ai-factory

LEGGI PRIMA
1. $S/HANDOFF.md: criteri, indicazioni già date e decisioni pronte
2. $D/NOW.md, sezione "Setup Skill And Skills"
3. $D/specs/ai-factory-roadmap/spec.md, sezioni Current Stage e Decisions
4. $D/specs/ai-factory-roadmap/rules-to-config.md: solo le sezioni che servono
Non riaprire D7 e da D18 a D42. Se $S manca, dimmelo: le linee L3, L4 e L6 ripartono da zero.

FASE 1: TU, IL COORDINATORE
Guarda git status in questo repo, nei due worktree anti-slop-checks e nei due anti-slop-fixes, e
salva lo stato iniziale. Crea nella cartella files della tua sessione una sottocartella per linea
e copiaci report.md, HANDOFF.md, proposal/ e gli script che servono. $S resta in sola lettura.
Gli script con percorsi fissi (env.sh) vanno adattati alla nuova cartella.

FASE 2: 4 AGENTI IN PARALLELO, Opus 5.6 high, tutti insieme in background
Ognuno legge il suo HANDOFF.md e il report in $S/challenge-L<numero>/, riproduce ogni problema
prima di correggerlo e scrive solo nella sua cartella.
- L1 Confronto con il branch di partenza (D7): le correzioni ci sono e i casi passano. Riesegui
  casi, mutanti ed errori inseriti, uno alla volta. Aggiungi il caso con base.sha vecchio.
  Può modificare anche compare_findings.py e compare_findings_cases.py in prototypes/.
- L3 Java e Spring: 10 correzioni da applicare. Prima decidi le tre liste (blocca, segnala,
  scarta) con i conteggi sul codice reale.
- L4 Go: 11 correzioni da applicare. Prima i due falsi verdi: configurazione mancante e
  commento che spegne anche il controllo del motivo.
- L6 CI: 10 correzioni da applicare. Solo proposta: nessun file di CI cambia nei repo.
Se rifare un pezzo da zero è più veloce che correggerlo, va bene.
Report finale di ogni linea, corto: risultato, cosa è provato e con quale comando, cosa no, al
massimo 6 decisioni con una raccomandazione ciascuna.

FASE 3: GIUDICI IN PARALLELO, contesto pulito, sola lettura
Appena una linea finisce, senza aspettare le altre, rifai tu le sue prove. Poi lancia due giudici:
- gpt-6.3-astra: confronta il risultato con le fonti e con le decisioni, in entrambe le direzioni.
- Opus 5.6 high: prova a romperlo con casi reali, eseguendo gli strumenti su copie.
Dai loro fonti e risultato, non le tue conclusioni. Ogni problema deve avere file, riga e prova.
Verifica tu ogni problema prima di farlo correggere. Ripeti finché nessuno dei due trova problemi
importanti. Dopo 3 giri fermati su quella linea e mostrami cosa resta.

FASE 4: CHIUSURA
1. Dopo ogni linea finita aggiorna rules-to-config.md, spec.md e NOW.md, poi esegui markdownlint
   sui file modificati e python3 docs/.knowledge/knowledge.py check.
2. Fammi un solo giro di /grill-me con le decisioni di L2, L3, L4, L5 e L6 insieme, D4 compresa.
   Unisci quelle che si sovrappongono. Una raccomandazione per ogni domanda, poi aspetta.

REGOLE
- Siamo in analisi. Senza il mio sì non creare la skill e non modificare skill, AGENTS.md, CI o
  la configurazione di questo repo. Niente git add, commit, push o pull request.
- Altre sessioni lavorano in questo repo, anche sulle skill. Nello stage ci sono modifiche loro e
  mie: non annullarle. Solo tu modifichi i documenti condivisi. Rileggili subito prima.
- Le linee AGENTS.md e Skills Evolution sono di altre sessioni: non toccare i loro file.
- Non cambiare i worktree anti-slop-checks e anti-slop-fixes, né i cloni in ~/code: solo copie.
- MAI eseguire go test in dx/infra, nemmeno in una copia: avvia terraform apply su Azure. Niente
  comandi terraform, az o aws verso account cloud. Non avviare Docker. Niente file in /tmp.
- Non reinventare la ruota e non fare over-engineering: un pezzo nostro solo se nessuno
  strumento lo sa fare. Complessità e dimensioni si segnalano, non bloccano.
- Prova ogni controllo su un caso giusto e uno sbagliato, e verifica che legga davvero i file.
- Usa subagenti, mai la CLI di Copilot. Se una linea si blocca, le altre continuano.
- Una risposta mancante non è un sì. Il titolo delle PR è rimandato da me: non riproporlo ora.
- Rispondi in italiano semplice: prima il risultato, frasi corte.
```

At the end of each session, update the decision status here and the next action
in [Current Work](../../NOW.md).
