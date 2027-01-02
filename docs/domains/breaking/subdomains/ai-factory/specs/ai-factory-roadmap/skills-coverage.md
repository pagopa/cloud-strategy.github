---
status: proposed
---

# Source Practices And Skills

This document lists each practice of the
[AI-DLC source](../../sources/2026-12-31-ai-dlc-space-manual-start.md) and says which
skill has it, which skill needs it, or why it does not apply. The
[section map](section-map.md) has one row for each section. This document goes one level
down, because a section can hold several practices and a summary loses some of them.

The [skills evolution](skills-evolution.md) owns the decisions and the method.

## How To Read The Tables

- **Line** is the line in the source.
- **State** compares the practice with the internal skills as they are today:
  - `present`: a skill already asks for it.
  - `partial`: a skill asks for a part, or only one of the skills that need it does.
  - `missing`: no internal skill asks for it.
  - `other`: `AGENTS.md`, the setup skill, CI, or the team owns it, not a work skill.
  - `n/a`: talk material or context, with no practice to apply.
- **Control later** says what to review when static analysis, tests, or CI exist:
  - `yes`: a control can own it. Then the prose can leave the skill, under D16.
  - `part`: the control owns the measurable part. The skill keeps the judgment.
  - `no`: it stays judgment.

The states are a reading of the skill files, not a test of agent behavior. A skill that
contains a sentence can still fail to change what an agent does. The
[last section](#evidence-for-the-present-rows) gives the skill line for each `present`
row. A `partial` or `missing` row has no such line yet. Find it before you change that
skill.

The first version of these tables had a row or a reason for each heading, and still lost
practices inside the sections. A second reader started from the source and found them. The
[second review](skills-evolution.md#second-review) says what changed.

## Guide

### AI-DLC Workshop — Software Factory ad avvio manuale

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G22 | 14 | A person starts each session. No event starts the agent | other | `AGENTS.md`, team | no |

### Come orientarsi

n/a. Links to the parts of the guide. The practices of line 18 are rows G2 and F1.

### Documento guida del workshop

Container.

### Costruire una Software Factory ad avvio manuale

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G23 | 37 | Hand over the rule, the test data, and the command, so that a failed check shows where to look | partial | `internal-skill-creator` evals, `internal-gateway-execute-plans` | part: resume test |
| G24 | 39 | Checks can be automatic. Acceptance, merge, and release are separate team decisions | other | `AGENTS.md`, team | no |

### Mandato operativo

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G1 | 43 | Start from a real recurring task and rebuild the last case from request, code, evidence, and review | missing | `internal-skill-creator`, step 1 | no |
| G2 | 45 | Find the first obstacle: what exists, which evidence proves it, what is missing | partial | `internal-skill-creator`, step 1 | no |
| G3 | 47 | A request for analysis does not authorize a change to the code | other | `AGENTS.md` in general: a request authorizes only the action that it names. It does not name analysis. One eval case passed on two models, one run each, with and without the removed gateway. In that case the user had already said "analysis only". Requests without those words, tested on 2026-12-31: 19 of 20 runs changed no file. The failure was on the economy model, with "How would you handle that?" | no |
| G4 | 47 | Stop on a missing prerequisite, used attempts, or contradictory evidence, and say what is needed to resume | partial | Gateways, one shared stop list | no |
| G5 | 49 | Explain the result to the person who decides: what happened before, who suffered from it, what changed | partial | `internal-to-spec-html` today. Extend to `internal-github-pr` and the final reports | no |
| G6 | 49 | Separate observed benefits from expected benefits | partial | `internal-github-pr`, `internal-skill-tester` | no |
| G25 | 43 | If there is no real case, ask for one and for the goal of the person | missing | `internal-skill-creator`, step 1; the owner that starts the work | no |
| G26 | 43 | Say where the last case needed help, and why | missing | `internal-skill-creator`, step 1 | no |
| G27 | 45 | Compare the case with all five capabilities, not only with the one that looks wrong | missing | `internal-skill-creator`, step 1 | no |
| G28 | 45 | Propose one intervention, its expected benefit, and how to measure it | missing | `internal-skill-creator`, step 1; `internal-skill-tester` | no |
| G29 | 49 | Report the cost and each missing fact in the delivery | partial | `AGENTS.md` asks for the evidence gaps. Add the cost to `internal-github-pr` | no |

### Quando il primo flusso è pronto

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G7 | 53 | A colleague starts the procedure in a new session, without the chat | partial | `internal-skill-creator` evals, `internal-gateway-execute-plans` | part: resume test |
| G8 | 53 | The colleague checks a valid case, recognizes a defect, and stops when data is missing | partial | `internal-skill-creator` evals | part: eval pack |

### Percorsi di lettura

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G30 | 69 | One agent works under team supervision. Skills are optional | other | `AGENTS.md`, team | no |

### Metodo AI-DLC

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G9 | 79 | Work goes from idea to evidence, and the person keeps the final decision | present | Gateways | no |

### Evidenze per il workshop

n/a. Quotations and images that support the talk. The practices of line 117 are rows R24, R25, and R27.

### Don’t automate a bad loop

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G10 | 135 | The agent runs a check, reads the result, and corrects the defect inside its limits, before a person looks | present | `internal-gateway-execute-plans`, `internal-tdd` | yes: verify command |
| G11 | 135 | Automate only a loop whose check separates a good result from a truncated one | missing | `internal-skill-creator`, step 1 | part |

### Preparazione della review

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G12 | 139 | First try to repeat the task from the documentation alone. Create a skill only if people rebuild the same steps each time | missing | `internal-skill-creator`, step 1 | no |

### Skill facoltative per il lavoro ripetuto

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G13 | 147 | For each skill, record purpose, activation, data, output, limits, responsible person, and overlaps | partial | `internal-copilot-audit`, `internal-skill-creator` | yes: catalog check |
| G14 | 147 | Say who updates the procedure when the flow changes | missing | `internal-skill-creator`, step 1 | yes: catalog check |

### Approfondimento facoltativo · I 24 principi di pstack

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G15 | 157 | Do not add 24 skills. First find a frequent correction. If a control covers it, do not duplicate it | partial | [Principles analysis](agents-analysis.md). No skill asks for it: `internal-skill-creator`, step 1 | no |
| G16 | 159 | Compare each principle with `AGENTS.md`, the gateways, the skills, and the controls, and name one real case | partial | [Principles analysis](agents-analysis.md) | no |
| G17 | 159 | State who decides when to ask for confirmation and when to remove an API | partial | `AGENTS.md`, practice 4 of the code skills | no |
| G18 | 161 | For an uncovered principle, compare three options on the same task: extend skills, one skill with references, separate skills | missing | `internal-skill-creator` | no |
| G31 | 157 | After a control covers a correction, measure if the correction still appears in review | missing | `internal-lesson-codification`, `internal-copilot-audit` | part |
| G32 | 159 | Record the principles that are in conflict with a rule of ours, not only the missing ones | partial | [Principles analysis](agents-analysis.md), `internal-copilot-audit` | no |
| G33 | 161 | Check which principles the agent uses when needed, and which manual corrections they avoid | missing | `internal-skill-tester`, `local-copilot-log-analyzer` | part |

The [pstack table](skills-evolution.md#the-24-pstack-principles) gives the skill for each
principle.

### Software Factory ad avvio manuale e definizione di Pocock

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| G19 | 185 | For each flow, keep one successful run and one case in which the agent must stop | missing | `internal-skill-creator` evals | part: eval checker |
| G20 | 191 | Define in advance which results justify keeping or extending the practice | partial | `internal-skill-tester` | no |
| G21 | 193 | Say which error the control found before the reviewer | missing | `internal-github-pr` | no |
| G34 | 185 | For each flow, check the access, the data, the time, the attempts, and the proof that the team receives | partial | Gateways, one shared card | part: receipt check |
| G35 | 193 | Say which human help is still necessary and what the maintenance costs | missing | `internal-skill-creator`, step 1; `internal-copilot-audit` | no |

### Workshop integrale

Container of the three acts. The practices of line 201 are rows G22, G24, and G30.

## Act I

### Atto I — Mettiamo in discussione la nostra strategia

Container.

### 1. La nostra esperienza con l’AI

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A12 | 218 | Count the clarifications that the next person must still ask | missing | `internal-lesson-codification`, handoff evals | part |

### 1.1. La mia esperienza

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A1 | 223 | Ask which result would make us reject the proposal | partial | `internal-gateway-critical-master`, `internal-gateway-writing-plans` | no |

### 1.2. Quattro situazioni familiari

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A2 | 227 | Look for the information that was missing in the last manual correction | missing | `internal-lesson-codification` | no |

### 1.3. La velocità che misuriamo

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A3 | 237 | Measure the time until acceptance, not the time until the first output | missing | `internal-skill-tester`, `local-copilot-log-analyzer` | part |

### 1.4. Dove si sposta il nostro lavoro

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A4 | 241 | The plan says who prepares the data, who evaluates the result, and which prerequisites are missing | partial | `internal-gateway-writing-plans` | no |

### 1.5. Quando sembra che tutto funzioni

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A5 | 245 | Choose the smallest case that separates two explanations. With pages of 50, use 51 records | partial | `internal-tdd` asks for the smallest input, not for the case that separates two explanations | part: property test |

### 2. Facciamo un passo indietro

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A13 | 274 | After a correction, repeat the step that failed | missing | `internal-lesson-codification` | part: regression test |

### 2.1. Il problema che non avevamo visto

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A6 | 277 | Follow the data to the first step where it differs from the expected value | partial | `internal-debugging` | no |
| A7 | 277 | Separate what is proved from what is assumed | present | `internal-debugging`, `internal-review-high-level` | no |

### 2.2. Guardiamo l’intero ciclo di sviluppo

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A8 | 285 | Connect the request, the proof, and the observation after release | partial | `internal-gateway-execute-plans`, `internal-devops-core-principles` | no |

### 2.3. AI-DLC e le tre fasi di AWS

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A9 | 289 | A report from production becomes a rule and a new acceptance case | partial | `internal-debugging`, `internal-lesson-codification` | part: regression test |

### 2.4. Cinque capacità che possiamo allenare

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A10 | 308 | For a failure, name the capability that was missing: analysis, preparation, reliability, collaboration, or improvement | missing | `internal-lesson-codification` | no |
| A14 | 320 | Preparation and collaboration belong to each phase, not to one step of the plan | missing | `internal-gateway-writing-plans` | no |

### 2.5. Il primo flusso della Software Factory

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| A11 | 322 | A colleague can start the procedure and recognize when it is finished | partial | `internal-skill-creator` | part |

## Act II: Analysis

### Atto II — Ripensiamo il nostro modo di lavorare

Container.

### 3. Analisi — Definire il problema insieme

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| N22 | 342 | Build a prototype only if the doubt changes a decision. Say which decision it resolved | missing | `internal-gateway-writing-plans` | no |

### 3.1. Comprendere prima di implementare

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| N1 | 344 | Separate the need from the solution that the request suggests | present | `internal-gateway-simple-task` | no |
| N2 | 344 | Define a term with one accepted case and one excluded case | partial | `internal-gateway-writing-plans`, `internal-gateway-simple-task` | no |
| N3 | 344 | Use the same terms in the requirement, the code, and the tests | partial | `internal-ddd`, the code skills | no |

### 3.2. Utilizzare l’AI per migliorare il nostro ragionamento

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| N4 | 352 | The agent looks for answers in the project before it asks. For open decisions it gives a reason and the consequence of the alternative | partial | `grill-me` looks for facts first. The consequence of the alternative is missing | no |
| N5 | 354 | Compare alternatives with the same criteria | partial | `internal-gateway-writing-plans` | no |
| N6 | 356 | Look for a counterexample against the preferred proposal | present | `internal-gateway-critical-master` | no |
| N7 | 358 | Collect the problem, the alternatives, and the open decisions in a navigable HTML specification | present | `internal-to-spec-html` | no |
| N8 | 360 | **Delusional Prompt**, step 1: ask for an ambitious result | missing | See [Q2](skills-evolution.md#the-delusional-prompt) | no |
| N9 | 360 | Step 2: the agent restates the problem in its own words | partial | Same | no |
| N10 | 360 | Step 3: agree on the scope and the acceptance proof before the product changes | partial | Same | no |
| N11 | 360 | An investigation or an isolated prototype can start immediately | partial | Same, `internal-tdd` | no |
| N12 | 362 | State the goal as a property and look for a counterexample | partial | `internal-tdd`, gateways; today only in `internal-python-project` | part: property test |
| N13 | 364 | Record a rule that remains open. Do not fill it with a guess | present | Gateways, `AGENTS.md` | no |
| N14 | 366 | A requirement names the actor, the action, the result, and the case in which the state changed in the meantime | missing | `internal-gateway-writing-plans` | no |
| N15 | 371 | Learn a technique on a real point of the repository, with a proof that shows its value | missing | `internal-ddd`, `internal-oop-design-patterns` | no |
| N23 | 369 | If the state changed in the meantime, the server refuses the action and the interface shows the updated state | missing | Practice 3, services and interfaces | part: integration test |
| N24 | 371 | Explain the technique, then evaluate its use with the team | missing | `internal-ddd`, `internal-oop-design-patterns` | no |

### 3.3. Portare l’analisi nel team

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| N16 | 373 | Bring the open decision to the person who owns it. Record the choice and why the alternative was rejected | partial | `internal-v2-knowledge` (ADR), `internal-gateway-writing-plans` | no |

### 3.4. Dall’idea all’implementazione

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| N17 | 377 | Split work into vertical slices that a person can try, not into technical layers | missing | `internal-gateway-writing-plans` | no |
| N18 | 377 | Each step has its acceptance example and its dependencies | partial | `internal-gateway-writing-plans` | no |
| N19 | 377 | The plan is temporary. Decisions and regression tests remain | partial | `internal-gateway-execute-plans` | no |

### 3.5. Quanto approfondire

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| N20 | 397 | Choose the depth by impact and by how easily the action can be undone | present | `AGENTS.md`, gateways | no |
| N21 | 397 | For an uncertain interface, build two minimal prototypes and let a user try them | missing | `internal-gateway-writing-plans` | no |

## Act II: Preparation

### 4. Preparazione — Creare le condizioni per lavorare bene

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P25 | 408 | Check that two separate sessions find the same source of a rule | missing | `internal-v2-knowledge` | part |

### 4.1. Immaginiamo l’arrivo di un nuovo collega

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P1 | 413 | A newcomer finds the decision, one example, and the first command | other | `AGENTS.md`, `internal-v2-knowledge` | part: clean-checkout job |
| P2 | 413 | Record the first step at which the newcomer needs help, then remove that obstacle | missing | `internal-lesson-codification` | no |

### 4.2. Context Engineering

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P3 | 417 | Put stable facts in `AGENTS.md`, procedures in skills, and task data in the conversation | partial | `AGENTS.md`, `internal-lesson-codification`: the task data in the conversation is missing | part: token check |
| P4 | 417 | Link one source. Do not copy it | present | `internal-v2-knowledge`, `internal-skill-creator` | part: link check |

### 4.3. Architettura e organizzazione del codice

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P5 | 421 | Code teaches the agent. Check that an example is correct before you follow it | missing | Practice 1 of the code skills | no |
| P6 | 421 | When a bad example appears, find the other occurrences, correct them, and block new ones | missing | Practice 1 | yes: lint rule |
| P7 | 421 | Test a new rule on a legitimate use before you apply it everywhere | missing | Practice 1, setup skill | part |
| P8 | 421 | For a mechanical migration, use a syntax-aware transformation | missing | Practice 4 | part |
| P9 | 421 | After a migration, search for remaining uses and remove the obsolete interface | partial | Practice 4 | part: dead-code check |
| P26 | 435 | Read the diff of an automatic migration. The same name in another context must not change | missing | Practice 4 | no |
| P27 | 435 | After a migration, repeat the tests of the callers before you delete the old path | partial | Practice 4 | part: test job |

### Deep Modules — La complessità che risparmiamo a chi usa il modulo

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P10 | 437 | A module exposes a small interface and hides the difficult steps | partial | Practice 2 | no |
| P11 | 437 | Explain the use to a colleague. If they must know hidden steps, the interface is not finished | missing | Practice 2 | no |
| P12 | 437 | Change the inside without changing the callers | missing | Practice 2 | part: contract test |
| P13 | 437 | Test the module with two requests at the same time and with an error in the middle of a write | partial | Practices 2 and 6 | part: integration test |
| P14 | 437 | Put the guarantee where it holds, such as a transaction or a unique constraint | partial | Practices 2 and 3, data and service skills; today only the transaction in `internal-java-spring-boot-development` | part |

### Confini e progettazione delle API

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P15 | 465 | Other modules use the public interface only | partial | Practice 5 | yes: import rules |
| P16 | 465 | Show one allowed and one forbidden dependency | missing | Practice 5 | yes: import rules (D23) |
| P17 | 465 | Put code where a reader expects to find it | partial | Practice 5 | no |
| P18 | 465 | Represent only valid states: one state field instead of several booleans | partial | Practice 3 | part: type checker |
| P19 | 465 | Validate network input at runtime. A static type does not validate it | present | Practice 3: `internal-nodejs-project`, `internal-java` | part |
| P20 | 465 | Use a refined type for a value with a rule, such as a validated ID | partial | Practice 3 | part: type checker |
| P28 | 471 | A forbidden import is forbidden for types too | missing | Practice 5 | yes: import rules |

### 4.4. Istruzioni, strumenti e competenze

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P21 | 490 | Use a layer for each need: instruction, skill, script, control | present | `internal-lesson-codification`, `internal-skill-creator` | no |
| P22 | 490 | Organize code by feature when one change would touch many folders | missing | Practice 5, as a question and not as a layout | no |
| P23 | 490 | Make the correct choice the easy choice | missing | Practices 2 and 3 | no |
| P29 | 516 | The error names the exact boundary that the import crossed | missing | Setup skill | yes: import rules |

### 4.5. Developer Experience e Agent Experience

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| P24 | 522 | People and agents use the same example, the same command, and get the same result from a clean session | other | Setup skill, CI | yes: verify command |

## Act II: Reliability

### 5. Affidabilità — Costruire prove credibili

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R1 | 526 | Choose in this order: remove the error at its source, an executable rule, a test, human judgment | missing | `internal-tdd`, `internal-lesson-codification` | no |
| R2 | 526 | Move a decision with one correct answer to a type, an interface, or a reusable command | partial | `internal-skill-creator`, setup skill | yes |
| R36 | 536 | Replace one expected ID with a repeated one: the total stays right and the test must fail | missing | Practice 6, `internal-tdd` | part: mutation testing |

### 5.1. Quando un test verde inganna

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R3 | 556 | Ask which defect would leave the test green | present | `internal-review-code`, `internal-python-script` | part: mutation testing |
| R4 | 556 | Test adjacent values through the public interface | missing | Practice 6, `internal-tdd` | part: mutation testing |
| R5 | 556 | Simulate the refusal of an external service and check the reaction of the application | partial | Practice 6 | no |
| R37 | 558 | If the order matters, read it in the result that the user sees | missing | `internal-tdd` | part: end-to-end job |
| R38 | 560 | Examine each surviving mutant. Some show a real gap, others do not | missing | `internal-tdd`, technique table | no |

### 5.2. Progettare la verifica insieme alla soluzione

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R6 | 562 | See the test fail for the expected reason, make the smallest change, then clean the code | present | `internal-tdd` | no |
| R7 | 562 | A bug starts with a reproduction | present | `internal-debugging`, `internal-tdd` | no |

### 5.3. Introdurre controlli deterministici

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R8 | 581 | Prove a control on one forbidden and one valid case | other | Setup skill | yes |
| R9 | 581 | The error message says how to correct the code | missing | Setup skill, skills that write validators | part |
| R10 | 581 | Narrow a rule before it blocks. Compare each occurrence with the base branch | other | Setup skill (D7) | yes |
| R11 | 581 | Put the defect back and see the control fail | partial | Setup skill, `internal-tdd` | part |
| R12 | 581 | Unused code from a tool is a candidate. Check dynamic uses before you delete it | missing | Practice 4 | part |
| R39 | 585 | Try the impossible combination and see the compiler refuse it | missing | Practice 3 | yes: type checker |
| R40 | 605 | A formatter applies the style, not a person | other | Setup skill | yes: formatter |
| R41 | 605 | Before you delete unused code, check the external entry points | missing | Practice 4 | part |

### 5.4. Provare il prodotto in esecuzione

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R13 | 607 | Keep a Feature Map: prerequisites, action, expected result, evidence | missing | Setup skill, products with a user interface only | part |
| R14 | 607 | Start the real application and keep the version, the data, the steps, and the image | partial | `internal-gateway-execute-plans`, `internal-review-code` | part: end-to-end job |
| R15 | 607 | Write "check not run" when it did not run | present | `AGENTS.md`, `internal-tdd` | yes: verify command |
| R16 | 607 | Choose unit, integration, contract, or end-to-end by the defect that each one can find | partial | `internal-tdd`, technique table | no |
| R17 | 607 | Update a golden file only with the reason for the difference | missing | `internal-tdd`, technique table | no |
| R42 | 618 | Save, open a new session, and compare the saved value | missing | `internal-tdd`, practice 6 | part: end-to-end job |
| R43 | 619 | A read-only user tries a change: it is refused and the data stays the same | missing | `internal-tdd`, practice 6 | part: integration test |
| R44 | 625 | The producer and the consumer agree on how the cursor of the next page works | partial | `internal-tdd`, technique table; today only a general contract test in `internal-java-project` | part: contract test |

### 5.5. Esplorare proprietà e stati

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R18 | 627 | Property test, together with one known case | partial | `internal-tdd`; today only in `internal-python-project` | no |
| R19 | 627 | State test: a forbidden transition fails and leaves the state unchanged | partial | `internal-tdd`, practice 3; today only in `internal-python-project` | no |
| R20 | 627 | Model-based test for sequences of operations. Compare the state with the model after each step | missing | `internal-tdd`, technique table | no |
| R21 | 627 | Differential test: compare the old and the new version during a rewrite. If they differ, the requirement decides, not the old version | missing | `internal-tdd`, technique table | no |
| R45 | 629 | Check that a wrong function does not satisfy the property. A function that always returns zero can pass | missing | `internal-tdd`, technique table | part: mutation testing |

### 5.6. Due tecniche da approfondire quando il rischio lo giustifica

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R22 | 650 | Fuzz a parser of external input. Keep the smallest failing case and check if the defect already existed | missing | `internal-tdd`, technique table | no |
| R23 | 650 | Use a formal method only for a critical rule, such as an exclusive assignment, with its assumptions declared | partial | `internal-tdd`; today only in `internal-python-project` | no |
| R46 | 654 | A formal result does not prove the released system. Check that system separately | missing | `internal-tdd`, technique table | no |
| R47 | 656 | Choose the formal technique by question: states, proof, constraints, or contracts at the boundary | partial | `internal-tdd`; today only in `internal-python-project` | no |

### 5.7. Torniamo al CSV con 50 operazioni su 347

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R24 | 662 | Write the exact rule: all and only the expected records, each one once | missing | Practice 6, `internal-tdd` | part: property test |
| R25 | 662 | Compare IDs and how many times each one appears, not only the count | partial | `internal-tdd` says that a count alone is not enough | no |
| R26 | 662 | Calculate the expected result without the query under test | partial | `internal-python-script`. Extend to practice 6 | no |
| R27 | 662 | Use a matrix of sizes around the limit: 0, 18, 50, 51, 347 | missing | Practice 6, `internal-tdd` | part |
| R28 | 662 | Test a stable order and a start from the second page | partial | `internal-python-script` for the order only | no |
| R48 | 668 | Separate the operation from what the page shows. The output stays identical from any starting page | missing | Practices 2 and 6 | part: integration test |

### Approfondimento · Il caso reale dei 284 test

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R29 | 688 | Many green tests do not prove that the application starts. Start it with the documented procedure | partial | `internal-tdd`, `internal-gateway-execute-plans` | yes: startup job |
| R30 | 688 | Test the start with an incomplete schema | missing | `internal-tdd`, services with a database only | part |
| R49 | 692 | Prepare an isolated database with the startup procedure of the application, check the migrations, act from the interface, and open the page again | missing | `internal-tdd`, services with a database only | part: startup job |

### 5.8. Dopo il merge

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| R31 | 694 | Say which version runs, and declare when only a local proof exists | partial | `internal-devops-core-principles`, service and cloud skills | part |
| R32 | 694 | Check an invariant at runtime. A partial file is not a success | partial | `internal-tdd` table, service skills; today only contracts in `internal-python-project` | yes: runtime check |
| R33 | 694 | Choose the trace or metric that would show the defect in use | partial | `internal-devops-core-principles`, service skills; today only alerts in `internal-gcp` | part |
| R34 | 694 | Limit the exposure with a feature flag or a canary release | present | `internal-devops-core-principles` | no |
| R35 | 694 | Record and replay, or simulate, a failure that depends on time or order | missing | `internal-debugging`, `internal-tdd` table | no |
| R50 | 696 | After an authorized release, repeat the path in production on controlled data | partial | `internal-devops-core-principles` | part |
| R51 | 698 | Detect a repeated cursor and record the failure of the export | missing | Services and scripts that read pages | yes: runtime check |
| R52 | 700 | Follow the complete operation with one correlated trace | missing | `internal-devops-core-principles`, service skills | part |
| R53 | 700 | Compare errors and times of the limited group before you extend the release | partial | `internal-devops-core-principles` prefers a progressive release, but does not say what to compare | part |
| R54 | 702 | In a simulation, control the random seed and the order of the events | missing | `internal-debugging`, `internal-tdd` | no |

## Act II: Collaboration

### 6. Collaborazione — Rendere il lavoro verificabile da un collega

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| C11 | 710 | Connect each criterion to the change, the proof, and the remaining risk | partial | `internal-github-pr` | part: required headings |

### 6.1. Il problema della conoscenza rimasta nella chat

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| C1 | 714 | Write the reason and the proof in the pull request, not only in the chat | partial | `internal-github-pr`: it has the proof, not the reason | part: required headings |

### 6.2. Ripensare la comunicazione con l’AI

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| C2 | 718 | Separate four things: observed, assumed, decided, and requested | partial | Gateway final report | no |
| C3 | 718 | For each doubt, name the check that would resolve it | partial | Gateways, `internal-review-high-level` | no |
| C12 | 720 | Agree on the form of the delivery when you delegate | partial | `internal-subagent-contract` for agents; gateways for people | no |

### 6.3. Ripensare la Pull Request

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| C4 | 722 | A pull request has five parts: criterion, alternatives, changes, checks and limits, risks and requested decision | partial | `internal-github-pr`: alternatives and requested decision are missing | part: required headings |
| C5 | 722 | Read the change twice: technical and functional | present | `internal-review-code` | no |
| C6 | 722 | Weigh impact and reversibility. A sent email cannot be undone | partial | `internal-review-code`, `internal-github-pr`: only risk and rollback today | no |
| C7 | 722 | Use human attention where types and lint cannot decide | partial | `internal-review-code` | no |
| C13 | 736 | Before an action that cannot be undone, check the targets with a run that has no effect | partial | `internal-bash-script`; extend to scripts and services | part |
| C14 | 747 | Review rules, skills, and prompts for the choices that need context, as you review code | partial | `internal-review-high-level` | no |

### 6.4. Una possibile review HTML navigabile

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| C8 | 749 | For a large change, show before and after, and give a reason for each skipped check | partial | `internal-to-spec-html`, after a trial: links to the diff are missing | no |
| C15 | 751 | For a visual change, attach a short recording and link it to the diff and the proof | missing | `internal-github-pr`, `internal-to-spec-html` | no |

### 6.5. Rendere il lavoro riprendibile

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| C9 | 762 | Record the last verified revision, the command, and the next step | partial | `internal-gateway-execute-plans`: the revision is missing | yes: receipt check |
| C10 | 762 | Test the handoff: another person resumes from the files alone | missing | `internal-gateway-execute-plans` evals | part |
| C16 | 764 | When a handoff fails, add only the information that was missing | missing | `internal-gateway-execute-plans`, `internal-lesson-codification` | no |

## Act III: Improvement

### Atto III — Rendiamo ripetibile il lavoro del team

Container.

### 7. Miglioramento continuo — Imparare dal lavoro quotidiano

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| I21 | 778 | Group the corrections by cause and cite the pull requests that show it | missing | `internal-lesson-codification` | no |

### 7.1. Osservare i nostri interventi ricorrenti

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| I1 | 783 | Collect the sentences that a person repeats to the agent | missing | `internal-lesson-codification`, `local-copilot-log-analyzer` | no |

### 7.2. Trasformare le correzioni in miglioramenti strutturali

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| I2 | 795 | Choose the fix by problem: document, instruction or control, script or skill, regression test, validator | partial | `internal-lesson-codification`: it lists owners, with no order between them | no |
| I3 | 805 | Look for the same error in several pull requests | missing | `internal-lesson-codification`, `internal-review-code` | no |
| I4 | 805 | Block new uses first. Then migrate the remaining callers | missing | Practices 1 and 4, setup skill | yes: lint rule |

### 7.3. Progettare una skill che valga la pena mantenere

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| I5 | 809 | First a written procedure that a colleague can follow. Then a skill, if it repeats and saves work | missing | `internal-skill-creator`, step 1 | no |
| I6 | 811 | A skill says when to use it, which data it needs, the essential steps, when to stop, and which evidence to return | partial | `internal-skill-creator`, step 3 | part: eval checker |
| I7 | 811 | Link long references only from the step that needs them | present | `internal-skill-creator` | yes: link check |
| I8 | 813 | Move a stable, repeated step to a script. Leave ambiguous evidence to a person | partial | `internal-skill-creator` has a place for scripts, but does not say when to create one | no |
| I22 | 813 | A verification skill chooses only the relevant paths of the Feature Map | missing | Setup skill, products with a user interface only | no |

### Anatomia di una skill di verifica

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| I9 | 827 | If data is missing, stop and name the missing prerequisite | partial | `internal-skill-creator` evals | part |
| I10 | 829 | If one reliable command is enough, document the command and do not create a skill | missing | `internal-skill-creator`, step 1 | no |
| I11 | 831 | Update the Feature Map in the same pull request as the change | missing | Setup skill | yes |
| I12 | 844 | Deletion test: remove **one** instruction and repeat equivalent tasks with and without it | partial | `internal-skill-creator`, `internal-skill-tester`: they compare versions, not one instruction | no |
| I13 | 844 | Keep an essential limit until an equivalent control is verified | missing | `internal-skill-creator` (D16) | no |
| I14 | 844 | The team that uses the skill maintains it | missing | `internal-skill-creator`, step 1 | yes: catalog check |

### 7.4. Verificare che stiamo realmente migliorando

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| I15 | 848 | Evaluate a known problem, a new case, and a task where the skill must stay inactive | partial | `internal-skill-creator` evals | yes: eval checker |
| I16 | 848 | Correct or retire a skill that adds useless steps or loses an important check | partial | `internal-copilot-audit`, `internal-skill-creator` | no |
| I17 | 850 | Same tasks, data, and criteria, with and without the instruction, more than once | partial | `internal-skill-tester`: one repeat by default, more only on request | no |
| I18 | 850 | Record quality, skipped checks, human interventions, time, and tokens | partial | `internal-skill-tester` | part |
| I19 | 852 | Blind grading, with the criterion fixed first | partial | `internal-skill-tester` | no |
| I20 | 852 | Check in the logs that the agent received the instruction. If it is uncertain, record a limit | partial | `internal-skill-tester` | part |

## Act III: The Factory

### 8. La Software Factory ad avvio manuale

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F16 | 859 | Record the suggestions that the agent still needed | missing | `local-copilot-log-analyzer`, `internal-skill-tester` | part |

### 8.1. La scheda con cui avviare un compito

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F1 | 864 | One card: who starts, result, delegation, prerequisites, proof, stop, delivery | partial | Gateways, one shared card | no |

### 8.2. Un solo agente, dalla richiesta alla verifica

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F2 | 876 | Show a good request, a good delivery, and a good stop | partial | Gateways | no |
| F3 | 876 | Keep the human decision separate from the result of the check | present | Gateways | no |

### 8.3. Inner Loop e Outer Loop — Eseguire un compito e governare il lavoro

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F4 | 884 | A block caused by a dependency is not a defect of the work. Report them separately | partial | Gateways, `internal-debugging` | no |
| F5 | 884 | Fast feedback first, wider checks later | present | `internal-tdd`, language skills | yes: verify command |
| F6 | 884 | Repeatable builds and isolated environments | partial | Setup skill, `internal-docker` | yes |
| F7 | 884 | Before new work, look for an existing issue or pull request and repeat the problem on `main` | missing | `internal-debugging`, `internal-github-pr` | no |
| F8 | 884 | Seven families of controls, chosen by risk | other | [Anti-slop stack](../../guides/anti-slop-stack.md), setup skill | yes |
| F9 | 884 | A task loop has explicit states and exits | partial | `internal-gateway-execute-plans` | part: receipt check |
| F17 | 897 | A hermetic build declares its inputs. A reproducible build gives the same artifact. Prove each one separately | missing | Setup skill, `internal-docker` | yes |

### 8.4. Autonomia progressiva

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F10 | 939 | Extend the delegation only with evidence | other | `AGENTS.md`, team | no |
| F11 | 939 | On stop, give the last successful step and the data needed to resume | partial | Gateways | part: receipt check |
| F18 | 947 | Each level of delegation has its own proof: reproduce, change, repeat a procedure | other | `AGENTS.md`, team | no |

### 8.5. Misurare il beneficio e il costo

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F12 | 953 | Compare similar tasks, with the thresholds fixed first | partial | `internal-skill-tester` | no |
| F13 | 953 | Measure the time to the first useful check and the tokens for each accepted change. Say how many tasks you observed | missing | `internal-skill-tester`, `local-copilot-log-analyzer` | part |
| F19 | 955 | Compare tasks with similar risk and size, in the same period | missing | `internal-skill-tester` | no |
| F20 | 955 | Record separately development, waiting, review, corrections, attempts, and maintenance | missing | `internal-skill-tester`, `local-copilot-log-analyzer` | part |
| F21 | 957 | If the benefit is uncertain, keep the current method and look for the cause | missing | `internal-skill-tester` | no |

### 9. Il primo esperimento da fare domani

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F22 | 971 | Choose an observed obstacle and record its cost before the change | missing | `internal-skill-creator`, step 1 | no |
| F23 | 973 | Deliver the procedure, the results, the limits, a proposal, and who maintains it | partial | `internal-skill-creator`, step 6 | no |

### 9.1. Torniamo ai problemi iniziali

n/a. Summary of the first act. The choice of a practice for each problem is in rows A10, I2, and F22.

### 9.2. Proponiamo tre esperimenti

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F14 | 984 | Change one thing at a time, for one observed obstacle | partial | `internal-skill-creator`, `internal-skill-tester`; today only in `internal-performance-optimization` | no |
| F24 | 994 | If no reliable comparison exists, name the data to collect next time | missing | `internal-skill-tester` | no |

### 9.3. Il criterio per giudicare il metodo

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F15 | 996 | Adopt, correct, or abandon. Then try a second case | partial | `internal-skill-tester` | no |

## Closing Material

### Domande e confronto

n/a. Questions for the audience. The question of line 1006 is in rows A11 and G7.

### Note per il relatore

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| F25 | 1010 | Say which examples are real and which are only illustrations | missing | `internal-skill-creator`, step 3 | no |

### Materiali locali

n/a. List of local files.

### Pagina iniziale dello Space

n/a. Description of the Space.

### Workshop AI-DLC

n/a. Description of the Space.

### Indice delle fonti AI-DLC

n/a. Index of external sources. The source text cites the practices that it uses.

### AWS

n/a. Links.

### Lauren Tan

n/a. Links.

### Intervista di Matt Palmer con Lauren Tan

n/a. Links with time marks.

### Matt Pocock

n/a. Links.

### Contenuto testuale degli allegati

| ID | Line | Practice | State | Destination | Control later |
| --- | --- | --- | --- | --- | --- |
| X1 | 1079 | A path or a file name states a limit of the code. In `src/sim/tick.hot.ts`, `hot` means that the file runs at each tick and must not allocate memory | missing | Practice 5 | part: rule on the path |
| X2 | 1079 | Two sides that must not import each other share only the common types | missing | Practice 5 | yes: import rules |
| X3 | 1081 | Unused exports are also bad examples that an agent can copy | missing | Practice 4 | yes: dead-code check |

The other attachments repeat practices that have a row above.

## Evidence For The Present Rows

Paths are relative to `.github/skills/`. Line numbers were read on 2026-12-31.

| ID | Skill line |
| --- | --- |
| G9 | `internal-gateway-execute-plans/SKILL.md` 40 and 107: no commit and no Git change by the agent |
| G10 | `internal-gateway-execute-plans/SKILL.md` 142 |
| A7 | `internal-gateway-critical-master/SKILL.md` 82, `internal-review-high-level/SKILL.md` 72 |
| N1 | `internal-gateway-simple-task/SKILL.md` 102 |
| N6 | `internal-gateway-critical-master/SKILL.md` 97 and 144 |
| N7 | `internal-to-spec-html/SKILL.md` 24-32 |
| N13 | `internal-gateway-simple-task/SKILL.md` 58-59, `AGENTS.md` |
| N20 | `AGENTS.md`, `internal-gateway-critical-master/SKILL.md` 49 |
| P4 | `internal-v2-knowledge/SKILL.md` 55 and 88 |
| P19 | `internal-nodejs-project/SKILL.md` 44, `internal-java/SKILL.md` 50 |
| P21 | `internal-lesson-codification/references/owner-decision-tree.md` 7-14 |
| R3 | `internal-review-code/SKILL.md` 97, `internal-python-script/SKILL.md` 138 |
| R6 | `internal-tdd/SKILL.md` 51 and 131 |
| R7 | `internal-debugging/SKILL.md` 68 and 108 |
| R15 | `internal-tdd/SKILL.md` 133-135, `internal-skill-tester/SKILL.md` 61 |
| R34 | `internal-devops-core-principles/SKILL.md` 35 |
| C5 | `internal-review-code/SKILL.md` 85-93 |
| I7 | `internal-skill-creator/SKILL.md` 92 |
| F3 | `internal-gateway-execute-plans/SKILL.md` 40 and 158 |
| F5 | `internal-tdd/SKILL.md` 123 |
