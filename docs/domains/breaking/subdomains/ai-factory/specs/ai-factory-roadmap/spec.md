---
status: proposed
---

# Pre-Factory Roadmap

This spec turns the [AI-DLC source](../../sources/2026-12-31-ai-dlc-space-manual-start.md)
into work on this repository. The [section map](section-map.md) lists the
proposed change for each source section. Nothing here is approved until its
row in [Decisions](#decisions) says `accepted`.

## Current Stage

The work is in analysis. The user confirmed this on 2026-12-31.

- The purpose is to understand what must change and why, in the skills and in
  `AGENTS.md`. [Current Work](../../NOW.md) gives the order.
- Do not start a phase or create a skill. The user allows trials of the controls only in
  the `anti-slop-checks` branches of `cloud-strategy-finops` and
  `eng-aws-authorization-v2`. See the [results](rules-to-config.md#trial-results). In this
  repository, the user approved only the changes of D29, the correction in D30, and the change to
  `local-sync-repos` in D40.
- The analysis ends only when the user says so.

| Analysis step | State |
| --- | --- |
| [AGENTS.md rules and pstack principles](agents-analysis.md) | Form and size are accepted. The [short draft](agents-draft-short.md) waits for the user's review |
| [Setup skill](setup-skill.md), [plan for the skills](skills-split.md), [rules to move](rules-to-config.md) | In progress. All are proposals. The configuration of the checks comes first (D18) |
| Internal skills, gateways first | Not started |
| Imported skills | Not started |
| Controls for each stack | Static checks: first [trial](rules-to-config.md#trial-results) done for Python, Bash, TypeScript, Bun, and Terraform, committed in both branches. Our own pieces are prototypes, not in the branches. D7 and D23 are not fully applied. CI: not started |
| [Catalog of rules](rules-to-config.md#rules-selected-from-the-internet) (D24 to D42) | Python and Bash: accepted and [applied here](rules-to-config.md#applied-here), except the shared pre-commit file. Node.js and TypeScript: [applied in finops](rules-to-config.md#applied-in-finops) without a commit, with the pre-commit hooks (D32). Bun: waits for a repository with Bun code. GitHub Actions, Terraform, Markdown, JSON, and YAML: measured, and the selections wait for the user (D38, D39, D42). The full official lists, Dockerfile, Java, and Go: not started. The product does not exist yet |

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

## Decisions

`open` waits for an answer. `reopened` was accepted, and the user wants to discuss
it again. `deferred` waits for the end of the analysis. The
user deferred D6. The agent deferred the other operational rows, because they
matter only when work starts.

On 2026-12-31 the user answered the first round with D18: the stack that verifies comes
first, and the text of the skills comes later. The user then accepted D19 and chose the
repositories for the trials. D7 and D20 to D23 are accepted too. D4 comes with CI.
D13 has no answer yet. D15 and D16 wait until the checks exist.

| ID | Decision | Recommendation | Status |
| --- | --- | --- | --- |
| D1 | When may the agent stop before the final review? | Six cases: ambiguous requirement with different results, simpler design than the one requested, public contract change that was not requested, destructive or external action, protected skill, contradictory or missing evidence | accepted |
| D2 | May the agent commit, push its own branch, and open the pull request? | Yes, when the user starts an execution task. Never merge | deferred |
| D3 | How large may a pull request be? | About 500 hand-written changed lines. Larger work is split. Generated and imported files go in separate pull requests | deferred |
| D4 | Must `main` require green checks? | Yes: a pull request plus `code-analysis` and `pre-commit` | open |
| D5 | Is the setup skill new, or part of `local-sync-repos`? | New and generic. `local-sync-repos` keeps the shared files | deferred |
| D6 | Which real repositories come first? | This repository, one Terraform repository with Bash and Python, one Java, one Node.js, then one that mixes all of them | deferred by the user |
| D7 | How are existing violations handled? | Compare each occurrence with the base branch, not the total: if A and B become B and C, C fails. Keep no list of old errors. See the [analysis](rules-to-config.md#existing-violations) | accepted on 2026-12-31 |
| D8 | May overlapping imported skills be retired? | Yes, after one approval of an exact list with evidence | deferred |
| D9 | Does this subdomain own the roadmap? | Yes. Widen its scope text, which now covers only incompatible changes | deferred |
| D10 | May the source document be public? | Yes, in the current form without third-party files | deferred |
| D11 | What is the verify command in every repository? | `./verify.sh`, with `--fast` for the inner loop. It needs only Bash, and it calls native tools | deferred |
| D12 | What happens when a repository already has a tool for a layer? | Keep it. Use the recipe default only for a missing layer | deferred |
| D13 | What does "the whole stack" mean for one repository? | Assess all seven families. Install a piece, or record why it does not apply. Use formal methods only for concurrent or complex states | open |
| D14 | What does the setup skill do for each family? | It installs static analysis, the test runner, and the feedback loop. It only reports on codebase shape, runtime, and formal methods | open |
| D15 | What may a skill say about verification, if it must not know the controls? | It says which proof the work needs. It names no tool, hook, or CI job. It may name a tool that is the subject of the work, such as the Terraform CLI. No new line in `AGENTS.md`: it already asks for the closest check | deferred by the user, after D18 |
| D16 | When may a rule leave a skill? | When its control passes on one bad and one valid case, and runs in each repository that uses that language. Work on one language at a time. Split a mixed rule: the measurable part goes to the tool | deferred, after D18 |
| D17 | What does the global part of the setup do? | It only installs tools on the computer. Rules, versions, and hooks stay in each repository, and CI repeats them | open |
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
| D33 | How does this repository get the strict check at commit? | Add one hook to the shared pre-commit file. It runs the static checks of `validate-code.sh` only where that script exists, so the other repositories do not change. First verify that no other repository has a script with that name | postponed by the user on 2026-12-31. The reason changed with D40: the file is no longer copied. Two other repositories have a script with that name, but a hook here no longer reaches them. The static checks take about 1.5 seconds. accepted on 2026-12-31 |
| D34 | What does `apply` do with files that already exist? | It adds only what is missing. For existing rules it stops, shows the differences, and does not overwrite. The first version does not change the pre-commit file: it reports the missing hooks. The owner of that file is decided with D33 | accepted on 2026-12-31 |
| D35 | How does the skill choose the controls? | It [analyzes the code](setup-skill.md#how-the-skill-chooses-the-controls) and separates what is always installed from what is specific to one repository. The first version covers the other languages too, not only Python, Bash, and Node.js | accepted on 2026-12-31 |
| D36 | What are the name and the place of the product and of the skill? | `ai-factory-gatekeeper`. The product goes in `tools/ai_factory_gatekeeper/`, and the skill is `internal-ai-factory-gatekeeper`. This replaces the working name in D31 | accepted on 2026-12-31 |
| D37 | What does the skill do, and what do the tools do? | The skill does only the setup: the controls, the configuration files, CI, and the pre-commit triggers. The tools, pre-commit, and CI do the checks. CI runs in parallel, to be as fast as possible. Pre-commit has triggers only for the technologies that the repository uses. Controls that are always installed, or that depend on the language, need no approval. Controls specific to one repository are proposed with evidence and wait for a yes. The first version waits for GitHub Actions, Terraform, Dockerfile, Java, and Go, in this order, but not for Bun | accepted on 2026-12-31 |
| D38 | Which GitHub Actions rules block? | The [selection](rules-to-config.md#github-actions-rules-proposed): actionlint, zizmor from medium confidence, and a time limit for each job | accepted on 2026-12-31 |
| D39 | Which Terraform rules block? | The [selection](rules-to-config.md#terraform-rules-proposed): format, `validate`, TFLint with the plugins of the clouds in use, and 19 Checkov rules. The other Checkov rules only report | accepted on 2026-12-31 |
| D40 | Who owns the pre-commit file? | The setup skill, because D37 gives it the triggers. `local-sync-repos` no longer copies `.pre-commit-config.yaml` and `_pre-commit.yml` to any repository. The user asked for this change now, before the setup skill exists. Until then each repository keeps its own copy. This replaces the pre-commit part of D34 | accepted on 2026-12-31, applied without a commit |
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
Riprendi il lavoro sul subdomain ai-factory in pagopa/cloud-strategy.github, branch
ai-factory-alpha-version.

Scopo: mettere su tutto lo stack anti-slop di Lauren Tan, come strumenti che verificano:
pre-commit, configurazione dei tool con le regole che mi aspetto, policy e poi CI. Non
voglio una skill che parla di verifica. Più avanti una skill di setup installerà lo stack
in ogni repo. Il mio intento è già scritto: non chiedermelo di nuovo.

Leggi in docs/domains/breaking/subdomains/ai-factory/, in quest'ordine:
1. NOW.md: la prossima azione
2. specs/ai-factory-roadmap/rules-to-config.md: regole per linguaggio, prove, errori già
   presenti, pezzi nostri
3. specs/ai-factory-roadmap/spec.md, sezioni Current Stage e Decisions
4. guides/anti-slop-stack.md
Apri setup-skill.md, skills-split.md e le schede in guides/anti-slop/ solo quando servono.
Non leggere tutto sources/: cerca solo la sezione che serve. I prototipi sono in
specs/ai-factory-roadmap/prototypes/.

Decisioni già prese, non riaprirle: D7, da D18 a D32, da D34 a D37, D40 e D41. In breve:
- Prima i check di static analysis, poi la CI. Il testo delle skill viene dopo.
- Le regole vivono nella configurazione di ogni repo. Pre-commit e CI le eseguono.
- Ogni errore si confronta con il branch di partenza, senza lista e senza noqa.
- Complessità e dimensioni si segnalano, non bloccano.
- Nelle variabili Terraform: type, poi description.
- Un solo prodotto Python nostro, solo per i controlli che nessuno strumento esistente sa
  fare. Non reinventare la ruota e non fare over-engineering.
- Le regole di giudizio restano nel catalogo come non verificabili.
- Il catalogo parte da Python e Bash. Il prodotto si installa prima in questo repo.
- Una sola skill internal, internal-ai-factory-gatekeeper. Fa solo il setup: controlli, file di
  configurazione, CI in parallelo e trigger di pre-commit solo per le tecnologie usate. I
  controlli li fanno gli strumenti, non la skill. Copia il prodotto in
  tools/ai_factory_gatekeeper/. Il prodotto parte con 3 controlli.
- La selezione Node.js, TypeScript e Bun è accettata. La parte Node.js e TypeScript è applicata
  nel branch di prova di finops, senza commit. npm: esbuild permesso, fsevents bloccato.
- Markdown, JSON e YAML sono linguaggi come gli altri: ognuno ha la sua suite di controlli.
- Il file di pre-commit è della skill di setup. local-sync-repos non lo copia più: modifica già
  fatta, senza commit.
- I contesti si dichiarano nel tool di ogni linguaggio. Si parte da una dipendenza
  permessa e una vietata. Un file fuori da ogni contesto fallisce.

Domande aperte, senza una mia risposta: non applicarle prima del mio sì.
- D38: regole GitHub Actions da bloccare, con prova nel branch di eng-aws.
- D39: regole Terraform da bloccare, con prova nello stesso branch.
- D42: regole Markdown, JSON e YAML da bloccare, con prova nei due branch.
- Titolo delle PR: passare da pull_request_target a pull_request nei 7 repo pubblici.
- D33: controllo severo al commit in questo repo. Il file di pre-commit non viene più copiato,
  quindi il vecchio motivo per rimandare non c'è più. Non toccare il file prima della risposta.
- Prova sui modelli della modifica a local-sync-repos, con internal-skill-tester.

Dove si prova: solo nei branch anti-slop-checks, in due worktree accanto a questo repo:
- ../cloud-strategy-finops.worktrees/anti-slop-checks: Python, Bash, TypeScript, Bun
- ../eng-aws-authorization-v2.worktrees/anti-slop-checks: Terraform, Python, Bash
Entrambi i branch hanno un commit e sono su GitHub, senza pull request. In finops ci sono
anche modifiche senza commit: non perderle. La rimozione di
detect_cost_anomalies.yml e di README copy.md è nella PR pagopa/cloud-strategy-finops#12.

Regole:
- Siamo in analisi. Non creare la skill e non modificare skill, AGENTS.md, CI o la
  configurazione di questo repo senza il mio sì. Nei branch di prova cambia solo la
  configurazione e i controlli, non il codice dei progetti. Non fare commit.
- Per le decisioni usa /grill-me con una raccomandazione per domanda e aspetta la mia
  risposta. Una risposta mancante non è un sì.
- Il lavoro su AGENTS.md è una linea separata: non toccare i suoi file.
- Rileggi ogni file subito prima di modificarlo: può cambiarlo un'altra sessione.
- Prova ogni controllo su un caso giusto e uno sbagliato, e verifica che legga davvero i
  file: più strumenti hanno già dato un falso verde.
- Usa gpt-6.3-astra per controllare le conclusioni importanti e modelli economici per
  le ricerche limitate. Usa subagenti, mai la CLI di Copilot.
- Rispondi in italiano semplice: prima il risultato, frasi corte.

In questo repo ci sono modifiche senza commit in docs/ e in local-sync-repos: non perderle.

Inizia dal punto 1 della prossima azione in NOW.md: riproponimi le domande aperte. Markdown,
JSON e YAML sono già misurati. Dopo ogni risposta aggiorna lo stato in spec.md e la prossima azione in NOW.md.
```

At the end of each session, update the decision status here and the next action
in [Current Work](../../NOW.md).
