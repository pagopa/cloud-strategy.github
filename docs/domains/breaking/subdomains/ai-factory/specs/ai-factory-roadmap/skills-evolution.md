---
status: proposed
---

# Skills Evolution

This document says how the `internal-*` skills should change to use the best parts of the
[AI-DLC source](../../sources/2026-12-31-ai-dlc-space-manual-start.md). The
analysis is finished, and its work is done or stopped: see the [order of work](#order-of-work).

The tools of the static analysis will take a part of this work: see
[what static analysis can take](#what-static-analysis-can-take). The [coverage tables](skills-coverage.md) say what to review for each
practice. The [plan for the skills](skills-split.md) owns the method to remove prose that
a tool replaces. This document owns what the skills must **gain**.

## Summary

1. Do not merge or retire skills now. One gateway was removed. No evidence shows that agents
   choose the wrong skill.
2. The largest gap is in the code skills. They tell the agent to follow the existing
   code, but not to check that this code is a good example.
3. Six practices close that gap. `internal-skill-creator` owns them. It adds to each code
   skill only the ones that are missing and that fit the language.
4. `internal-tdd` becomes the only place that chooses the testing technique by risk.
5. Two examples in our skills taught a proven defect. Three more needed a label or a better
   case. They are corrected.
6. The Delusional Prompt belongs where a piece of work starts, not in all skills.
7. The second analysis lost practices too. A list of headings is not enough: see
   [second review](#second-review).

## Decisions

These IDs are local to this document. The [roadmap](spec.md#decisions) owns the D numbers.

| ID | Decision | Status |
| --- | --- | --- |
| E1 | Merges and retirements stay out of the plan until real cases show a wrong skill choice | accepted |
| E2 | The additions to `internal-skill-creator` are fixed now, and applied after the checks and CI (D18) | accepted |
| E3 | `internal-skill-creator` owns the six practices. A code skill gets only the missing and suitable ones, in the words of its language | accepted |
| E4 | `internal-tdd` is the only place that chooses the technique by risk. Language skills name the tool and keep the test decisions that depend on the language or framework | accepted. D15 is accepted too: the skill says which proof the work needs, and uses the tool that the repository has. The skill `internal-ai-factory-creator` installs the tools |
| E5 | Correct the two defects and improve the three examples, as separate work | accepted. Done on 2026-12-31 and approved by the user |
| E6 | Remove `internal-gateway-idea` only, with the [destinations](#removal-of-the-gateway) below. The loss of the saved permissions without a plan is accepted | accepted. Done on 2026-12-31 and approved by the user |
| E7 | One owner for each piece of work does the Delusional Prompt dialogue. Later skills receive the result | accepted. The short general rule for `AGENTS.md` was tested and gave no gain: see [the text](#the-delusional-prompt) |
| E8 | A general process prevents new omissions: a short rule in `AGENTS.md`, after a test, and a small new skill | accepted. The skill is done on 2026-12-31 and approved by the user. The rule was tested and gave no fewer errors: see [process](#where-the-rules-go) |
| E9 | Three pieces of work come before the checks of D18, one at a time: the examples, the removal of the gateway, the new skill. All other skill changes still wait for D18 | accepted on 2026-12-31. All three are done. The user asked to do the last two together |

## The Six Practices For Code Skills

The aim is code that an agent understands and can change safely. Each practice has a
condition, because no practice is universal.

| # | Practice | What the skill asks | Do not use it when |
| --- | --- | --- | --- |
| 1 | Correct example | Before you follow existing code, check that it does not skip a rule. If it does, find the other occurrences, correct the reference example, and block new copies. Try the new rule on one legitimate use | The task does not include the other places. Then use a correct example, report the bad one, and do not clean outside the scope |
| 2 | Deep module | The caller knows the data, the outcomes, and the guarantee. The module hides the order of the steps, the transaction, and the recovery. A small number of parameters is not the measure. Proof: change the inside, and no caller changes | The code has one caller and no hidden step. A new layer would only add names |
| 3 | Valid states | Three separate things. A type or one state field excludes impossible combinations. The boundary validates external input at runtime. A rule decides which transitions are allowed, and a refused transition leaves the state unchanged | The language or format has no useful types. Then drop only the type part. Keep the boundary validation and the transition rule |
| 4 | Remove the old | Migrate the callers, repeat their tests, then delete the old path. Search for remaining uses, also dynamic ones and external entry points. For a mechanical change, use a syntax-aware tool | The interface is public or published. Then deprecate it and keep it until the consumers move |
| 5 | Visible boundaries | Name the public interface, one allowed dependency, and one forbidden dependency. Two sides that must not import each other share only common types. A path can state a limit, such as `hot` for code that must not allocate memory | The repository already has a layout. Follow it, and do not impose a folder tree |
| 6 | Test that finds the defect | Name the defect. Use values next to the limit, such as 50 and 51. Compare the exact content: a count alone is not enough. The domain says if a value can appear more than once. Calculate the expected result without the code under test. Use the real path once | A native validator proves the property. Then do not write another test |

### State Of Each Code Skill

`yes` means that the skill asks for it. `part` means that one side is missing. `no` means
that the skill does not ask for it. `-` means that it does not fit.

| Skill | 1 Example | 2 Module | 3 States | 4 Old code | 5 Boundaries | 6 Test |
| --- | --- | --- | --- | --- | --- | --- |
| `internal-python` | no | - | no | no | - | part |
| `internal-python-project` | no | part | part | part | part | part |
| `internal-python-script` | no | part | part | no | - | part |
| `internal-bash` | no | - | no | no | - | part |
| `internal-bash-script` | no | - | part | no | - | part |
| `internal-nodejs` | no | - | part | no | - | part |
| `internal-nodejs-project` | no | part | part | no | part | part |
| `internal-java` | no | - | part | no | - | part |
| `internal-java-project` | no | part | part | no | part | part |
| `internal-java-spring-boot-development` | no | part | part | no | part | part |
| `internal-go` | no | part | no | part | no | part |
| `internal-docker` | no | - | - | no | part | no |
| `internal-github-actions` | no | part | part | part | part | part |
| `internal-tf` | no | - | part | no | - | - |
| `internal-terraform` | no | part | part | part | part | part |
| `internal-aws-lambda` | no | part | part | no | part | part |
| `internal-ddd` | - | part | part | - | yes | - |
| `internal-oop-design-patterns` | no | part | part | no | part | part |

Practice 1 is missing in every code skill. Practices 3 and 4 are next. Go and Docker had
the largest gaps in the first reading. The row of Go was corrected on 2027-01-01: the skill
already asks for the tests of the packages that use a changed name.

Read each cell again, with its exact line, before you change that skill. The second review
corrected six skills of this table.

For Bash, Docker, and GitHub Actions, translate the practices. A deep module in an Action
hides the order and the recovery of its steps from the workflow that calls it. A valid state in Bash is an argument that is
checked before the first write.

## Testing Techniques

`internal-tdd` now has this table in its reference `test-techniques.md`. Some techniques
also exist in the
[Python project reference](../../../../../../../.github/skills/internal-python-project/references/testing.md).

| Risk | Technique | Do not use it when |
| --- | --- | --- |
| A limit or a page size | Cases next to the limit, with exact results | The behavior has no limit |
| A rule for many inputs | Property test, plus one known case. Check that a wrong function, such as one that always returns zero, does not pass | There are few values: use a table |
| A state with allowed and forbidden steps | State test. After a refusal, the state is unchanged | The state has no transitions |
| A long sequence of operations | Model-based test. Compare with the model after each step | The sequence is short and fixed |
| A rewrite that must keep the behavior | Differential test: old and new version on the same input. If they differ, the requirement decides. The old version is not always right | The behavior must change |
| Two parts that agree on a format | Contract test | Both parts change together in one module |
| A large generated output | Golden file, with the reason for each update | A few exact assertions are enough |
| A parser of external input | Fuzzing. Keep the smallest failing case. Check if the defect already existed | The input is trusted and small |
| A green test that may be weak | Mutation testing on a small critical module. Examine each surviving mutant | The target is the whole repository: it is too slow |
| Wrong connection between correct parts | Integration or end-to-end run of the real application | The logic is pure |
| Dependence on time, order, or concurrency | Two requests at the same time, record and replay, or a deterministic simulation | The code has no shared state |
| A result that can be partial | Invariant at runtime, such as expected records equal to written records | The result cannot be partial. An atomic write can still be incomplete |
| A critical rule, concurrent or not | Formal technique chosen by question: states, proof, constraints, or contracts. Declare its assumptions, and test the released system separately | The code is ordinary |

The language skill says which proof the work needs and uses the tool that the repository
has (D15). It also keeps the decisions that only the language knows, such as the test levels in
`internal-java-project`. A technique does not replace the direct assertions on the result
and on the rollback.

Order of choice, before the table: remove the error at its source, then an executable
rule, then a test, then human judgment.

## The Delusional Prompt

The question was: does it make sense in all the skills?

**Decision: no.** The practice has three parts: ask for an ambitious result, let the agent
restate the problem, and agree on the scope and the proof before the product changes. The
three parts are one dialogue. It happens once, with **one owner: the skill that starts the
work**. The skills that load later receive the goal, the counterexample, and the proof.
They do not ask again.

Not all requests go through a gateway. The owner is the first of these that applies:

| Who starts the work | What it gets |
| --- | --- |
| A gateway, for unclear or large work | The full dialogue |
| `internal-skill-creator`, for a skill | The full dialogue. The proof is the eval pack |
| A code skill that the user calls directly | One line: if no goal or proof was agreed and the readings lead to different code, ask one question. If they are clear, continue |
| `internal-tdd`, loaded later | It receives the goal as a property to break, with a counterexample |
| Format, routing, pull request, security, and cloud operation skills | Nothing. Here ambition can widen the scope or the risk |

A prototype can start before the agreement only if the user permits it. It stays isolated.

Reasons:

- The same text in about 50 skills repeats the dialogue when a task loads several skills.
- The source limits ambition to the **result**. The change stays small. Without that
  limit, the agent can write more code than requested, against `AGENTS.md`.
- Each copy must be maintained and tested.

`AGENTS.md` already asks one question when the readings lead to different edits. The user
asked if the practice can go there. Yes, as a short general rule, because `AGENTS.md`
reaches the work that no skill starts. Proposed text:

> **Agree on the Goal Once.** For large or unclear work, state the problem, the result, one
> case that would prove the result wrong, and the check, before you edit. Do it once: a
> skill that loads later uses the same answers. Be ambitious about the result, not about
> the size of the change.

The full dialogue stays in the gateways and in `internal-skill-creator`.

**Tested on 2026-12-31:** the rule gave no difference. See the
[results](agents-comparison.md#test-of-the-three-texts-inside-a). Recommendation: do not add it.

## Changes To Internal-Skill-Creator

These changes are [applied](#result-of-step-2). This table stays as the source of each
addition.

| Step | Addition | Coverage IDs |
| --- | --- | --- |
| 1 Preflight | Ask if a skill is needed. Rebuild one real case. If one command, a document, or a control is enough, stop there. Say where the case needed help, compare it with the five capabilities, and propose one intervention with a benefit and a measure. Record the cost before the change, the responsible team, and who updates the skill | G1, G2, G11, G12, G14, G15, G25 to G28, G35, F22, I5, I10, I14 |
| 2 Requirements | Use the dialogue (E7). If the work derives from a source, list its practices with a state before writing | N8 to N12, E8 |
| 3 Author | A skill says when to use it, which data it needs, the essential steps, when to stop, and which evidence to return. Compare a code skill with the six practices, and add only what is missing and suitable | I6, I9 |
| 3 Author | Treat each example as real code. It must obey the rules of the skill, and a check must run it when possible. Label an example that is only an illustration | P5, P6, F25 |
| 3 Author | Create a script when the agent repeats the same mechanical steps. Say in which case | I8 |
| 4 Evals | A known case, a new case, a case where the skill stays inactive, and a case where the agent must stop | G8, G19, I9, I15 |
| 5 Evaluate | Deletion test for **one** instruction: same tasks, with and without it. Change one thing at a time. Compare tasks with similar risk and size. If the benefit is uncertain, keep the current text | I12, I17, F14, F19, F21, F24 |
| 6 Close | Remove text that repeats the code or that a verified control guarantees. Keep an essential limit until the control passes D16: it refuses one bad case, accepts one valid case, and runs in each repository that uses the language. Report the limits and who maintains the skill | I13, F23, D16 |

Put the six practices in one new reference of the creator, not in its `SKILL.md`. Only
work on a code skill must load it. A code skill must not link to that reference, because
each bundle must be self-contained. The creator writes the suitable part in the words of
the language.

To bring the practices to all the code skills, work on one skill at a time:

1. Fill one row of the matrix with the exact lines of the skill.
2. Correct the examples of that skill.
3. Add the missing practices, with as few lines as possible.
4. Remove weak lines when the deletion test permits it.
5. Compare the old and the new version on the same tasks.

Proposal: start with Go or Docker, which have the largest gaps and are short. D25 gives
the order of the rules catalog, Python and Bash first. It does not give the order of this
pilot. The user decides it.

## Other Skills

| Skill | Change | Keep |
| --- | --- | --- |
| `internal-gateway-writing-plans` | Vertical slices, one term with an accepted and an excluded case, state changed in the meantime, who prepares the data and who evaluates, two prototypes for an uncertain interface | One retained plan |
| `internal-gateway-simple-task` | Shorter brief scaled by risk, shared task card, terms with one excluded case | One bounded session |
| `internal-gateway-execute-plans` | Last verified revision, last successful step, handoff test. A blocked dependency is not a defect | State and receipts |
| `internal-gateway-critical-master` | A second, separate mode: completeness from the source. Today it only attacks the thesis | Counterexample |
| `internal-debugging` | Smallest case that separates two explanations. Check existing issues and `main`. Record and replay | Reproduction first |
| `internal-tdd` | The technique table and the order of choice | Four postures |
| `internal-review-code` | Same error in several pull requests. Say what types and lint do not cover | Technical and functional reading |
| `internal-review-high-level` | For work derived from a source, start from the source and compare with the coverage table of the author. Name the check that would resolve each doubt | Evidence first |
| `internal-github-pr` | What happened before and who suffered from it, rejected alternatives, requested decision, observed and expected benefit, each criterion with its proof and remaining risk | Scope, risk, rollback, proof |
| `internal-lesson-codification` | Order: remove the cause, control, test, prose. Today the skill lists the owners with no order. Record the repeated sentence and the missing capability. After the fix, repeat the step that failed | One owner for each lesson |
| `internal-skill-tester` | One instruction at a time, skipped checks, human interventions, time to the first useful check, tokens for each accepted change | With and without, blind grading |
| `internal-copilot-audit` | Purpose, trigger, data, output, limits, responsible team, and overlap for each skill | Catalog audit |
| `internal-devops-core-principles` | Version in use, one correlated trace, errors and times compared before the release is extended, statement when only a local proof exists | Feature flags, rollback |
| `internal-ddd` | One meaning for each term in code and tests. Teach a technique on a real point of the repository | Boundaries |
| `internal-oop-design-patterns` | Name what the pattern hides or which change it makes easier. If it does neither, do not add it | Decision before pattern |
| `internal-performance-optimization` | Path that states a limit, such as `hot` | Baseline before and after |
| `internal-to-spec-html` | Trial on one large change: before and after, reason for each skipped check | Navigable specification |
| `internal-v2-knowledge` | Rejected alternative in the ADR. First point at which a new colleague needs help | One owner for each document |
| `internal-subagent-contract` | The brief states which source sections it excludes, and why | One brief, one result |
| `internal-terraform-import`, `internal-cloud-policy` | One permitted and one refused case for each guardrail | Provider proof |
| `internal-kubernetes`, `internal-kubernetes-deployment` | Runtime signal for the defect. An accepted apply is not a ready service | Rollout proof |
| `internal-aws`, `internal-azure`, `internal-gcp`, `internal-github-platform`, `internal-azure-devops` | Statement when only a local proof exists. Last successful step on stop | Platform decisions |
| `internal-excel` | Compare the records, not only the count. The data says if duplicates are valid | Data integrity |
| `internal-json`, `internal-yaml`, `internal-markdown`, `internal-makefile`, `internal-mermaid`, `internal-microsoft-markitdown`, `internal-copilot-docs-research` | No addition. Review them when static analysis exists: tools can take most of the format rules | Short size |

`local-*` skills are operational tools of this repository. They need no change, except
`local-copilot-log-analyzer`: repeated sentences, time to acceptance, and tokens for each
accepted change.

## Removal Of The Gateway

**Done on 2026-12-31.** The user confirmed the removal of `internal-gateway-idea` only. The
other four gateways stay, with the retained plans and their receipts. The rest of this
section keeps the state before the removal, with its line numbers.

Result:

- `internal-gateway-writing-plans` offers a critical review for high-risk work, separates the
  need from the suggested solution, and asks for shared terms.
- One eval checks "analysis only". Two models passed it, with and without the change. The
  request said "analysis only". Later 20 requests without those words were tested: 19
  changed nothing.
- `INTERNAL_CONTRACT.md` sends an unclear request to one question.
- `internal-gateway-critical-master` proposes a redesign from first principles when its
  verdict is `reframe`. The user approved it on 2026-12-31, and it is done.

`internal-gateway-idea` has 1,356 words. It also gives guarantees. The user accepted
these destinations and losses.

| Guarantee or part | Destination |
| --- | --- |
| Analysis only: no code, plan, or test before the user asks | `AGENTS.md`: a request authorizes only the action that it names. Check with one eval that this is enough |
| The user chooses explicitly when to write a spec or a plan | `internal-gateway-writing-plans` already needs an explicit request. `/mattpocock-to-spec` is called by the user |
| Critical review before a spec or a plan, with a user decision for each open finding | **Real loss.** Proposal: `internal-gateway-writing-plans` offers it for high-risk work, and does not make it mandatory |
| Authorized paths and actions, kept after a pause or a compression | `internal-gateway-execute-plans` keeps them for a plan. **Lost** for a conversation with no plan |
| Recovery record of a conversation | **Lost.** Proposal: a short handoff in `NOW.md`, on request |
| Question rounds, facts first | `grill-me` has several rounds and a final confirmation |
| Need separate from the suggested solution, shared terms | `internal-gateway-simple-task` has the first. Add both to `internal-gateway-writing-plans` |
| Ambitious result, restated problem, agreed proof | The owner that starts the work (E7) |
| `redesign-from-first-principles` | `internal-gateway-critical-master` proposes it. The plan applies it only on request |
| Seven-option menu and continuation capsule | Not moved. No evidence shows a benefit |
| Default route for an unclear request | See below |

`INTERNAL_CONTRACT.md` line 303 sends an unclear request to `internal-gateway-idea`. The
metadata of the skill forbids an implicit start. The two rules are already in conflict.
Proposal: replace line 303 with the `AGENTS.md` rule, which asks one question. The user
can call `grill-me` for a longer interview.

`grill-me` is an imported skill. It stays unchanged.

Consumers to update in the same change:

- Policy and inventory: `INTERNAL_CONTRACT.md` (lines 91, 125, 300, 303),
  `.github/INVENTORY.md`, and `LESSONS_LEARNED.md`.
- Commands: `Makefile` (line 14 lists the tests of the skill),
  `.github/tools/tokens/rules.py`, `.github/scripts/benchmark-skill-tokens.py`.
- Skills: `internal-gateway-simple-task`, `internal-gateway-writing-plans`,
  `internal-gateway-execute-plans`, and the evals of these three and of
  `internal-to-spec-html`.
- Tests: `test_gateway_openai_metadata.py`, `test_plan_run_protocol.py`,
  `test-rule-coverage.py`. `test_makefile_skill_script_references.py` already forbids an
  old command name of this skill: decide if it stays.
- Documents: the [section map](section-map.md) (row 3.1) and the
  [principles analysis](agents-analysis.md) (row `redesign-from-first-principles`), and
  the [coverage tables](skills-coverage.md) (row G3).
- Other repositories that received the skill through the sync. Their list is not checked.

`.github/CHANGELOG.md` and the `.specs/` history keep the name.

## Examples To Correct First

An agent copies an example that it finds nearby. The second review read the five examples
again. Two had a proven defect. Three were not wrong, but they could teach a bad habit.

All five are corrected. The table keeps the state before the correction, with its line
numbers. Three choices were open:

- The composite test extracts the archive and compares names and contents, not only the
  list of files.
- The logging example counts real records, instead of a label.
- The Python example returns the ID and the state as two fields.

The Dockerfile was not built, because no Docker daemon was available. Its npm commands ran
on a small project.

| Example | Kind | Problem | Correction |
| --- | --- | --- | --- |
| [Dockerfile patterns](../../../../../../../.github/skills/internal-docker/references/dockerfile-patterns.md), line 20 | Defect | The runtime stage copies `node_modules` from the build, with the development dependencies. The skill says the opposite | Install only runtime dependencies in the final image |
| [Composite release](../../../../../../../.github/skills/internal-github-actions/references/composite-release.md), lines 31-39 | Defect | The test passes with an empty archive | Compare the list of files in the archive with the fixture |
| [Logging and reporting](../../../../../../../.github/skills/internal-python-project/references/logging-and-reporting.md), lines 33-46 | Label | The function returns fixed numbers and imports nothing. It is an illustration, and the text does not say so | Say that the import is omitted, or count real records |
| [Python examples](../../../../../../../.github/skills/internal-python-project/references/examples.md), lines 22-25 | Improvement | State and ID share one string, such as `active:42`. A test covers this contract | Separate the two fields, or say that the format comes from outside |
| [Node.js examples](../../../../../../../.github/skills/internal-nodejs-project/references/examples.md), lines 11-19 | Improvement | The ID check accepts any truthy value, and the test covers only the refusal. `"unknown"` is right only if the contract allows it | Validate the ID, test a valid and an invalid case, declare the default |

The first search for other bad examples was a reading of the code skills only. After step A,
the user asked for a run of the examples in the internal skills. The run found more defects in
eight skills: `internal-github-actions`, `internal-bash`, `internal-bash-script`,
`internal-python-script`, `internal-aws-lambda`, `internal-cloud-policy`,
`internal-skill-tester`, and the Node.js test. They are corrected. Most of them have a test
that fails on the old text.

The run could not build Docker images, start a real GitHub Actions job, or use a cloud
account. `internal-docker` now has an eval pack, but no model has run it.

## The 24 Pstack Principles

`AGENTS.md` gets one short rule for each principle (A4). The skills keep only the detailed
method.

| Principle | Skill that holds the method | Gap |
| --- | --- | --- |
| laziness-protocol | None, `AGENTS.md` | None |
| foundational-thinking | `internal-ddd`, practice 3 | Data structure before code |
| redesign-from-first-principles | `internal-gateway-critical-master` | New owner after the removal |
| attack-the-premise | `internal-gateway-critical-master` | None |
| subtract-before-you-add | `internal-skill-creator`, practice 4 | Deletion test for one line |
| minimize-reader-load | Practice 2 | Hidden steps |
| outcome-oriented-execution | Gateways | Agreed proof |
| experience-first | None | Only products with users. No action now |
| exhaust-the-design-space | `internal-gateway-writing-plans` | Two prototypes |
| build-the-lever | `internal-skill-creator` | None |
| model-the-domain | `internal-ddd`, practice 3 | States and terms |
| boundary-discipline | Practice 5 | Allowed and forbidden case |
| type-system-discipline | Practice 3 | Almost absent |
| make-operations-idempotent | `internal-aws-lambda`, `internal-python-script`, `internal-bash-script` | Not general |
| migrate-callers-then-delete-legacy-apis | Practice 4 | Remaining uses, codemod |
| separate-before-serializing-shared-state | `internal-subagent-contract` | Not for application code |
| prove-it-works | `internal-tdd`, `internal-gateway-execute-plans` | Real application |
| fix-root-causes | `internal-debugging` | None |
| sequence-verifiable-units | `internal-gateway-writing-plans` | Vertical slices |
| test-behavior-not-implementation | `internal-tdd` | None |
| explain-the-number | `internal-performance-optimization`, `internal-skill-tester` | Not general |
| guard-the-context-window | `internal-subagent-contract` | None |
| never-block-on-the-human | Gateways | Shared stop list (D1) |
| encode-lessons-in-structure | `internal-lesson-codification` | No order between owners today |

The latest [AGENTS.md draft](agents-draft-v2.md) does not contain the rules about valid
states and about migrating callers. If that draft wins, the code skills are the only place
for practices 3 and 4.

## What Static Analysis Can Take

The [coverage tables](skills-coverage.md) mark each practice. A first test on paper used
45 rules of `internal-python-script`. Two models classified them independently.

| Result | Rules |
| --- | --- |
| Both say judgment | 23 |
| Both say that a control can own it | 10 |
| Both say that the code already shows it | 5 |
| The models disagree | 7 (15.6%) |

Do not extend this result to the other skills. It is one skill, on paper, with no control
running. Rules with disagreement need a real tool rule before a decision.

Review this document when the first language has working checks:

1. For each row marked `yes`, name the control and its bad and valid case.
2. For each row marked `part`, split the sentence and keep the judgment.
3. Remove the prose only under D16.
4. Check that the control says how to correct the code. Without that message, the agent
   still needs the prose.

## Why The First Analysis Missed Many Practices

The session log shows these facts.

| Fact | Effect |
| --- | --- |
| The first run read the complete source, with no truncated part | Partial reading is not the cause |
| The session was compressed before the first answer. The summary contained no mention of the Delusional Prompt, section 4.3, deep modules, codemods, section 5.8, or pstack | The answer came from the summary, not from the source |
| The section map was read and even noted as the base for each point. It was not used as a checklist | Nothing showed the missing sections |
| The thesis came first: change the creator, merge, retire. The points that supported it were selected later | The rest looked less important |
| The first table omitted sections 3.1 to 3.3, 5.7, 5.8, 6.1, 6.4, and 7.1, and chapters 4 and 9. The answer did not say so | The user had to find the gap |
| The first request to the judge said that sections 3, 5, 6, 7, and 8 matter most | The judge received the same blind spot. It attacked the thesis and did not check the coverage |
| The section map has one row for each section. Row 3.2 does not mention the Delusional Prompt | A complete map can still lose a practice |

**Probable main cause:** no visible list of source practices existed before the thesis, so
an omission left no trace. The compression made it worse, but a list on file would have
survived it. The log shows the order of the facts. It does not prove the cause.

### Second Review

The second analysis had the list: 87 headings of 87, and 160 rows. The independent reader
still found gaps, and a check against the files confirmed them.

| Found | Result |
| --- | --- |
| Practices joined in one row, or hidden in a section marked "n/a" | 62 rows added. The total is now 222 |
| States given from memory, without a skill line | 17 states changed: 8 were too good, 9 were too bad. Two more destinations were wrong |
| "Five defects" in the examples | Two defects and three improvements |
| A `Makefile` target that does not exist, in the list of consumers | Corrected |
| Guarantees of the gateway without a destination | Added to the table above |
| Steps 1 to 3 of the order of work start before D18 | Marked as proposals |

Two objections were not accepted. Evidence for C5 exists in `internal-review-code`, lines
85-93. The idea of line 564, to see the test fail before the change, is already in row F5.

**What this proves:** a check of the headings is necessary, but it gives false confidence.
It says that a section was visited. It does not say that its practices were taken.

The defect is general. It applies to each task that derives work from a long document,
such as a policy, a specification, or a contract.

## Process Improvements

| # | Improvement | Who | Kind |
| --- | --- | --- | --- |
| 1 | Before any thesis, write a coverage file with **one practice for each row**: source line, state, destination. Do not join practices. A part marked "n/a" needs a reason | The author of the analysis | Procedure |
| 2 | A state such as `present` needs the file and the line that prove it. Without a line, the state is `to verify` | The author | Procedure and control |
| 3 | A script compares the headings of the source with the file. It fails for a missing heading, a line outside its section, a repeated ID, or a `present` row without proof | Script | Control |
| 4 | A reader with a clean context starts from the source, not from the table. Then the two lists are compared in both directions | Independent reader | Procedure |
| 5 | Another request attacks the thesis. Neither request says which sections are important | `internal-gateway-critical-master` | Procedure |
| 6 | After a compression, read again the source lines that support the answer | The author | Procedure |
| 7 | The user sees the coverage before the thesis when the decision is hard to reverse | The author | Procedure |
| 8 | An eval has a long source with a practice in an unlikely place, such as an attachment, and two practices in one paragraph | Eval pack | Test |

Scale the process by risk. For a short source, rows 1 and 2 are enough. For a policy or a
plan that changes many files, use rows 1 to 6. Row 7 is for decisions that are hard to
reverse.

### Where The Rules Go

The user asked for a general fix. An earlier version of this section put the rules in
`internal-gateway-writing-plans`. That was wrong: the skill starts only when the user asks
for a plan, and the omissions happened in an analysis with no plan. The user accepted
two places:

- **`AGENTS.md`** holds the short rule. It is always loaded, in each synchronized
  repository.
- **A small new skill**, such as `internal-source-coverage`, holds the method, the script,
  and the eval. It starts when work derives from a long source: a policy, a specification,
  a contract, a guide, or a set of requirements. It names no project and no technology.

Proposed text for `AGENTS.md`:

> **Cover the Source.** When a conclusion derives from a document, list what the document
> asks, with its lines, before you form the conclusion. Prove each state with a file and a
> line, not from memory. After a context compression, read those lines again. Say which
> parts you did not use.

| Error | What prevents it | Place |
| --- | --- | --- |
| The thesis came before the list | List first | `AGENTS.md`, method in the skill |
| The answer came from the summary of a compressed session | Read the source lines again | `AGENTS.md` |
| The omissions were not declared | Say which parts were not used | `AGENTS.md` |
| States were given from memory | A file and a line for each state. The script refuses a `present` row without them | `AGENTS.md`, script |
| A section was missing | The script compares the headings | Script |
| Practices were joined in one row | One practice for each row, and an independent reader | Skill |
| The judge received the blind spots of the author | The request to the reader names the source and gives no list of important parts | Skill |

**Done on 2026-12-31:** [`internal-source-coverage`](../../../../../../../.github/skills/internal-source-coverage/SKILL.md) has the method, the
[script](../../../../../../../.github/skills/internal-source-coverage/scripts/check_coverage.py) with its tests, and seven eval cases. The script
receives the source and the coverage file as arguments. The two rules for `AGENTS.md` were
[tested](agents-comparison.md#test-of-the-three-texts-inside-a) and gave no fewer errors.
Recommendation: do not add them.

Model runs on 2026-12-31, with one frontier model and one economy model, one to three runs
for each case:

- **Long source:** with the corrected method, the frontier model passed two of two runs and the
  economy model two of two. Without the skill, each model failed its one run. One economy
  answer still claimed that its list was complete.
- **Decision that is hard to reverse:** the frontier model passed with and without the skill,
  so this case shows no gain for it. The economy model wrote the final order in the first
  run. After the corrections it did not write it in four runs, but only one of the four
  passed all the checks. The others left out or joined rows, did not ask for a check of the
  list, did not say that the earlier summary was wrong, or named a wrong box as a candidate.
- **The other four cases:** the frontier model passed all with the skill. The economy model
  passed three of four.

**Correction of the decisions that are hard to reverse, same day.** Two judges checked it, and
all numbers below use the stricter final checks:

- **Deletion case, economy model:** 4 of 4 runs pass, twice. With the text before the
  correction, 0 of 4 pass. No run chose a box before the reply of the user.
- **Signature case (new):** the economy model passes 3 of 4, and the frontier model 1 of 1. No
  run gave a yes or wrote a mail. The run that failed starts with "not yet".
- **Long source, economy model:** 2 of 4 runs pass with the old text and 2 of 4 with the new
  text. The file is right, but the answer shortens its rows. Use a frontier model for it, or
  read the coverage file and not only the answer.
- **Not run again on the last text:** the other four cases, and a hard decision when the agent
  may not write files.

When an agent must use the skill, name it. Without the name, a frontier model loaded it in 6 of
8 runs, and an economy model in 0 of 8.

[Runs with a longer `AGENTS.md`](agents-comparison.md) gave no better result. So test the
two new rules with and without the text, and keep a rule only if it helps. The work on
`AGENTS.md` is separate: this document proposes the text and changes no draft.

A script cannot say that a state is right, or that no practice is missing inside a
section. The independent reader reduces that risk and does not remove it.

## Order Of Work

D18 puts the static checks first. Steps A to C are small and separate. The user accepted
them before D18 (E9). Steps A, B, and C are done and approved. The user also accepted that
steps 2 and 3 start when the Python and Bash checks pass locally, without the CI.

| Step | Work | Starts when |
| --- | --- | --- |
| A | Correct the two defects and improve the three examples | Done |
| B | Remove the gateway, with its guarantees and consumers | Done and approved |
| C | Create the general skill with its script and eval. Propose the two rules to the work on `AGENTS.md` | Done and approved. The two rules were tested: no gain |
| 1 | Checks for Python and Bash, then CI | D18, already accepted |
| 2 | Change `internal-skill-creator` and `internal-tdd` | Done on 2027-01-01. Not committed. See [the result](#result-of-step-2) |
| 3 | Bring the practices to one code skill, compare, then continue | **Stopped on 2027-01-01.** The [trial on Go](#trial-of-step-3-on-go) did not show an improvement |
| 4 | Review this document and remove the prose that a control replaces | No rule can leave today. See [the list](rules-to-config.md#rules-ready-to-leave-the-skills) |

### Result Of Step 2

Two judges read the two skills: one compared them with this document, one tried to break
them. Their confirmed problems are corrected.

- `internal-tdd` chooses the technique by risk. In the last runs 6 of 6 answers were right:
  three for a case with a limit and three for a case with no special risk. The old skill
  already passed most of these checks, so the gain is small.
- `internal-skill-creator` has the six practices in one reference. It adds the missing ones,
  says why a practice does not fit, and writes one limit: the rules apply to the code that
  the request changes. It asks for a comparison, and keeps the old skill without a gain.
- **Open:** with the economy model the creator never states the case that would prove the
  result wrong (0 of 3), and adds a search for callers even for a program with one caller (3 of 3).
  Use the stronger model to write or change a code skill.
- The last small text corrections came after the runs.

### Trial Of Step 3 On Go

On 2027-01-01 an old and a new `internal-go` were compared on the same four tasks, with two
models and three repeats: 24 answers for each version. The rule for the verdict was written
before the runs. A grader that did not know the version read all the answers.

| Measure | Old | New |
| --- | --- | --- |
| Structure that the practices ask for | 0 of 18 | 11 of 18 |
| Behavior checks | 24 of 24 | 24 of 24 |
| Answers with a change outside the request, or a needless layer | 4 of 24 | 12 of 24 |
| Cost | 80 credits | 100 credits |

**Verdict: no improvement.** The rule allowed fewer than 3 more answers with such a remark.
There are 8 more. Two judges confirmed the verdict. `internal-go` and the other code skills do
not change.

What the trial teaches:

- "Exclusive states" works: one typed state field in 6 of 6 answers, against 0 of 6.
- "Remove the old" is dangerous without a limit. In 3 of 6 answers an existing command-line
  option stopped working, and nobody had asked for it. A command name, an option, and a
  configuration value are public interfaces.
- "Deep module" did not work: no answer of either version moved all the callers to one
  shared function.

Limits: all the sessions of the stronger model also loaded the skill of this repository. The
clean data is only for the economy model: structure 0 of 9 and 4 of 9. The behavior checks do not
cover the option that stopped working.

Possible next trial, if the user wants it: only "exclusive states", with a limit that keeps
the zero value, the error texts, and the exported names unless the request names them.

## Limits

- The states come from a reading. Only the Go skill was compared with agent runs.
- The matrix has one value for each cell. The exact lines are needed before each change.
- The use of the skills in other repositories is not checked. A repository that received
  `internal-gateway-idea` keeps it until the next sync.
- No evidence shows that the six practices, as written for Go, improve the code that
  agents write without side effects. The extension is stopped.
- The second review did not run models or the code of the examples. It did not open the
  external links of the source, the synchronized repositories, or the complete session log.
- A third reader can still find missing practices. The number 222 is not a proof of
  completeness.

## Resume In Another Chat

One prompt resumes all the work of this subdomain. It is in
[the roadmap](spec.md#resume-in-another-chat).
