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
  `eng-aws-authorization-v2`. See the [results](rules-to-config.md#trial-results).
- The analysis ends only when the user says so.

| Analysis step | State |
| --- | --- |
| [AGENTS.md rules and pstack principles](agents-analysis.md) | Form and size are accepted. The [short draft](agents-draft-short.md) waits for the user's review |
| [Setup skill](setup-skill.md), [plan for the skills](skills-split.md), [rules to move](rules-to-config.md) | In progress. All are proposals. The configuration of the checks comes first (D18) |
| Internal skills, gateways first | Not started |
| Imported skills | Not started |
| Controls for each stack | Static checks: first [trial](rules-to-config.md#trial-results) done for Python, Bash, TypeScript, Bun, and Terraform. CI: not started |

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
repositories for the trials. D7 is the next question. D4 comes with CI. D13 has no answer
yet. D15 and D16 wait until the checks exist.

| ID | Decision | Recommendation | Status |
| --- | --- | --- | --- |
| D1 | When may the agent stop before the final review? | Six cases: ambiguous requirement with different results, simpler design than the one requested, public contract change that was not requested, destructive or external action, protected skill, contradictory or missing evidence | accepted |
| D2 | May the agent commit, push its own branch, and open the pull request? | Yes, when the user starts an execution task. Never merge | deferred |
| D3 | How large may a pull request be? | About 500 hand-written changed lines. Larger work is split. Generated and imported files go in separate pull requests | deferred |
| D4 | Must `main` require green checks? | Yes: a pull request plus `code-analysis` and `pre-commit` | open |
| D5 | Is the setup skill new, or part of `local-sync-repos`? | New and generic. `local-sync-repos` keeps the shared files | deferred |
| D6 | Which real repositories come first? | This repository, one Terraform repository with Bash and Python, one Java, one Node.js, then one that mixes all of them | deferred by the user |
| D7 | How are existing violations handled? | Ratchet by occurrence | open |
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

## Out Of Scope

- Event triggers, scheduled agents, and automatic merge.
- Formal methods. No current risk in this repository justifies them. D13 can change
  this for other repositories.
- Import of the 24 pstack principles as separate skills. The
  [principles guide](../../guides/agents-md-principles.md) keeps the reference.

## Resume In Another Chat

Paste this prompt:

```text
Riprendi il lavoro sul subdomain ai-factory in pagopa/cloud-strategy.github.

Scopo: mettere su tutto lo stack anti-slop di Lauren Tan. Una skill di setup, globale
e per ogni repo, installa static analysis e verification. Le altre skill tengono solo
la prosa che gli strumenti non possono decidere e non sanno che i controlli esistono.
La skill di setup è l'eccezione: li conosce, li installa e li prova.
Il mio intento è già scritto: non chiedermelo di nuovo.

Leggi in docs/domains/breaking/subdomains/ai-factory/, in quest'ordine:
1. NOW.md
2. guides/anti-slop-stack.md
3. specs/ai-factory-roadmap/rules-to-config.md, setup-skill.md e skills-split.md
4. specs/ai-factory-roadmap/spec.md, sezioni Current Stage e Decisions
Apri le schede in guides/anti-slop/ solo quando servono, una alla volta.
Non leggere tutto sources/: cerca solo la sezione citata dalla scheda.

Regole:
- Siamo in analisi. Non creare la skill, non modificare skill, AGENTS.md o CI e non fare
  commit. Prova i controlli solo nei branch anti-slop-checks di cloud-strategy-finops e
  eng-aws-authorization-v2 (worktree separati).
- D18 è decisa: prima i check di static analysis, poi la CI per la verification. Il testo
  delle skill viene dopo. Le altre decisioni aperte sono nella tabella. Usa /grill-me con una raccomandazione per domanda e aspetta la
  mia risposta. Una risposta mancante non è un sì.
- Il lavoro su AGENTS.md è una linea separata: non toccare i suoi file.
- Rileggi ogni file subito prima di modificarlo: può cambiarlo un'altra sessione.
- Usa gpt-6.3-astra per controllare le conclusioni importanti e modelli economici per
  le ricerche limitate.
- Rispondi in italiano semplice: prima il risultato, frasi corte.

Inizia dalla prossima azione in NOW.md. Dopo ogni risposta aggiorna lo stato in
spec.md e la prossima azione in NOW.md.
```

At the end of each session, update the decision status here and the next action
in [Current Work](../../NOW.md).
