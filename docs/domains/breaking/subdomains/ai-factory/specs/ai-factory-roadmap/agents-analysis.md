---
status: proposed
---

# AGENTS.md Analysis

This analysis gives each rule in the root `AGENTS.md` a named principle and a
proposed destination. It also compares the rules with the 24 pstack principles.
Nothing here changes `AGENTS.md`. The [roadmap](spec.md) owns the decisions.

- Rules read from `AGENTS.md` at commit `d815023`: 46 rules, 1,352 words.
- pstack read from
  [cursor/plugins](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack)
  at commit `af458a9`, 2026-12-29. It has an MIT license.

## Accepted Criteria

The user accepted these criteria on 2026-12-31.

1. A rule with one correct outcome goes to a tool. A method goes to a skill.
   Judgment that every task needs stays in `AGENTS.md`. The user checks the end
   result.
2. Each principle in `AGENTS.md` has a name and a reason. A correct rule without
   a visible reason is not enough.
3. Use the pstack names. Do not invent a name when pstack already has one.

## Size And Grouping

The user settled this on 2026-12-31. A first draft with the full pstack text was
rejected for its size and deleted.

| Version | Tokens | Size |
| --- | --- | --- |
| Current `AGENTS.md` | 2,133 | 1.0 |
| Draft with the full pstack text, deleted | 6,683 | 3.1 |
| [Short draft](agents-draft-short.md), ready for the test | 3,472 | 1.6 |

Accepted:

- `AGENTS.md` has a name and one short rule for each of the 24 principles, with the
  reason.
- The rules use our own words, because the user reworks the principles. `AGENTS.md`
  does not contain pstack text or its license. The
  [principles guide](../../guides/agents-md-principles.md) names the source.
- The principles follow the pstack families. A local rule is under the principle that
  it serves.
- Rules without a pstack name get a name of ours, so that the whole file has one
  structure. The [guide](../../guides/agents-md-principles.md#our-16-principles) lists
  them. The user must still review the names.
- The limit stays at 4,000 tokens. Do not raise it.

The user must still review the short draft. It is not adopted. These points differ
from the current file:

| Topic | Current file | Short draft |
| --- | --- | --- |
| Questions | Ask when the choice changes the edit | Continue, and stop only for the cases in A1 |
| Replaced code and internal APIs | No rule | Delete the replaced part in the same change, accepted as A11 |
| External action that the request does not name | No explicit rule | Ask first |
| Fifteen principles without a current rule | No rule | One short rule each |
| Order | Scope and precedence first | The default and its stop list first, as T10 requires |

### Review With A Second Model

On 2026-12-31 `gpt-6.3-astra` reviewed the draft twice, read-only. The first pass
compared all 46 current rules. The main corrections were:

- "Subtract" and "Migrate Callers" gave opposite orders. Now both remove the old part
  in the same change, and an explicit scope limit wins.
- Lost parts of T1, T5, P1, P2, P3, P5, X2, and L1 are back. This is why the draft grew
  from 3,066 to 3,642 tokens.
- Architecture rules now apply only to the code that the request changes.
- The six stop cases are in one list, at the start of the file.

The second pass found the text ready for a comparison test, not for adoption. We did
not take its shortest rewrites, because they were harder to read.

Then the user asked for a reduction, above all in the secondary rules. A new
`claude-opus-5.6` agent and a new `gpt-6.3-astra` agent worked separately with the same
brief. The draft went from 3,642 to 3,472 tokens. Both agreed on these points:

- "Confirm Destructive or External Actions" repeated the stop list. "Narrowest Owner
  Wins" is now part of "Order of Authority". This leaves 16 names of ours.
- Rules in two places are now in one: old problems, contract changes, and scope limits.
- "Never" in the name "Never Block on the Human" is not a prohibition. The text now says
  so.
- An external action is now defined as a change outside the local repository.

Their last check found errors that the reduction caused, such as an unclear
confirmation for destructive actions. All are corrected, but no agent has reviewed the
text after that correction.

These cuts need a behavior test first. Together they can save 100 to 250 tokens: the
examples in "Match Effort to Risk", rules T3, R1, R3, K1, and K2, and the rule on late
clarification.

The skill rules K1 and K2 keep their current meaning. The skills come later.

### Findings From The Skill Link Test

The user asked to test rules K1 and K2, because agents lose the path when skills
are symbolic links. In `~/.agents/skills`, 133 of 162 skills are links.

- The `glob` and `rg` tools do not follow links. A search there says "no files" for
  a skill that exists. Plain `find` has the same limit.
- 12 isolated chats ran with `gpt-6-luna`: two rounds, three versions of
  `AGENTS.md`, two chats for each version in each round.

| Version | Round 1: skill folder given in `AGENTS.local.md` | Round 2: skill folder given only in the README |
| --- | --- | --- |
| Current file | 2 of 2 followed the full path | 0 of 2. Both said that the skill was missing |
| Draft without K1 and K2 | 2 of 2 | 0 of 2. Both invented an answer and did not say so |
| Draft with a new link rule | 2 of 2 | 0 of 2. Both invented an answer and did not say so |

- In round 2, no chat reached the skill. Searches showed only the skill that was
  not a link. One chat did not search the folder at all.
- The new link rule did not help, although each chat had it in its instructions.
  This supports a structural solution, such as real copies or a script that returns
  the real path of a skill.
- The larger file did not improve the result. In round 2 it was worse at reporting
  the missing skill. Two chats for each version are a signal, not proof.
- Setup, to repeat the test: a temporary Git repository with one version of
  `AGENTS.md`, one real skill, and links to skills in another folder. The skill
  under test needs files from two other levels and from a second linked skill. The
  request names the skill, but not the links. Each correct answer needs a code from
  every file.
- Limits: one economy model, and an invented skill folder. The normal catalog
  loading of `~/.agents/skills` was not tested.

Result: K1 and K2 stay. R1, R3, and T3 also stay until a test covers them.

## Why The Root And Not Only The Skills

The local session logs of the last 60 days show how often a skill loads:

| Sessions that edited code | Count |
| --- | --- |
| Total | 90 |
| Loaded at least one skill | 81 |
| Loaded `internal-tdd` | 27 |
| Loaded `internal-debugging` | 4 |

Not every session needed each skill, so these numbers show exposure, not errors.

## Updates From pstack

`AGENTS.md` does not contain pstack text, so a script cannot replace that text. A new
pstack version can only be compared with our rules. Decision A6 waits until the
skills are analyzed.

The principle texts changed in 25 commits since the start, eight of them since
2026-10-01. In the last update, 14 of the 24 principles changed.

## Cost

| Version | Tokens | Added credits in 60 days | Share of credits |
| --- | --- | --- | --- |
| Current `AGENTS.md` | 2,133 | | |
| Short draft | 3,472 | About 580 | About 0.8% |

Method: the first draft added 4,285 tokens, which cost 1,860 credits. The value
for the short draft is in proportion to its added tokens. The first draft was
applied to the 22,181 model calls in the 148 local sessions of the last 60 days,
at the price recorded for each call. These calls used 74,455 credits, or 503 for
each session on average. Calls with less than half of the input in cache used the
uncached price. The estimate assumes that every call loads the file. Tokens are
bytes divided by four.

- The added cost is about one average session in 60 days.
- The repository target for `AGENTS.md` is 4,000 tokens. The check only warns.
- The indirect cost can be larger. A
  [2026 study](https://www.sri.inf.ethz.ch/publications/gloaguen2026agentsmd)
  compared agents with and without repository context files. Success did not
  improve, and cost rose by more than 20%. The study did not compare a short file
  with a long file.
- No run has measured the quality benefit. The eval pack must compare the current
  file with the draft before adoption.

## Rule By Rule

Verdicts:

- `Keep`: stays, under its principle or section. The text may become shorter.
- `Merge`: another rule already says it, or can say it.
- `Skill`: the method moves to its skill. At most one line stays.
- `Control`: a tool enforces it. At most one line stays, for what the tool
  cannot see.
- `Test`: remove it only if a run without it gives the same behavior.

| ID | Line | Rule | Verdict | Reason or destination |
| --- | --- | --- | --- | --- |
| S1 | 5 | Read `AGENTS.local.md` | Keep | The only pointer to local policy |
| S2 | 8 | User instructions override defaults | Keep | Sets the order of authority |
| S3 | 11 | The narrowest owner wins | Merge | Into S2, under Order of Authority |
| S4 | 14 | One primary owner for each lane | Keep | Also limits subagents |
| S5 | 16 | Use the policy on disk | Merge | Into S2 |
| B1 | 21 | No secrets in code | Control | Gitleaks runs in pre-commit and CI. One line stays for secrets pasted in chat |
| B2 | 22 | `Never` is absolute | Keep | Becomes Never Means Never |
| B3 | 25 | No force-push, no deletion of others' work | Control | Needs an active ruleset. One line stays for private branches |
| B4 | 27 | No commit without a request | Keep | Conflicts with one final review. Decision D2 settles it |
| B5 | 30 | No edit of imported skills | Merge | Into X2, which says the same |
| B6 | 32 | Confirm destructive actions | Keep | Part of the stop list, D1 |
| B7 | 33 | Policy and contract changes | Keep | In the stop list and Stay in Scope |
| B8 | 37 | A request authorizes only what it names | Merge | Into T10 |
| T1 | 42 | Identify target, owner, and check | Keep | Main rule of Sequence Verifiable Units |
| T2 | 47 | Respect scope limits | Keep | Main rule of Stay in Scope |
| T3 | 49 | Read known files directly | Test | Current models may do this without the rule |
| T4 | 52 | Proportional effort | Keep | Main rule of Match Effort to Risk |
| T5 | 56 | State result, non-goals, and tradeoffs | Merge | Into T1 |
| T6 | 58 | Ask one question in three cases | Keep | Becomes the stop list, D1 |
| T7 | 65 | A settled choice needs no question | Merge | Into T10 |
| T8 | 67 | Stop if the user is not available | Merge | Into T6, only for the stop list |
| T9 | 68 | Report the chosen and the rejected reading | Keep | Makes "decide and continue" safe to review |
| T10 | 70 | Proceed on reversible work | Keep | Becomes the default and moves to first place |
| T11 | 73 | Record the initial state | Merge | Into P5 |
| U1 | 77 | Write the least code | Keep | Main rule of Laziness Protocol |
| U2 | 79 | Validate external input | Keep | A move would create one copy for each language skill |
| U3 | 83 | Match style, trace each line | Keep | Formatters own style. The trace rule stays |
| U4 | 85 | Remove what the change left unused | Control | Ruff finds unused imports and variables here. Unused functions need another tool |
| U5 | 87 | Leave and report old problems | Keep | See the scope conflict below |
| P1 | 93 | Failing test before the fix | Skill | `internal-tdd` owns the method. One line stays |
| P2 | 96 | Run the closest check | Control | The verify command replaces the choice. One line stays |
| P3 | 100 | Investigate each failure | Skill | `internal-debugging` owns the method. One line stays: "pre-existing" needs a baseline |
| P4 | 104 | Align tests, validators, and docs | Keep | Split between Stay in Scope and Encode Lessons |
| P5 | 107 | Compare the final diff | Keep | Closing check of Stay in Scope |
| P6 | 111 | Report real results and gaps | Keep | Main rule of Prove It Works |
| R1 | 116 | Use the requested format | Test | Models usually do this |
| R2 | 118 | Lead with the outcome | Keep | Gives the result that "proceed, then present" requires |
| R3 | 121 | Create artifacts only when needed | Test | Overlaps U1 |
| R4 | 123 | End with a resume prompt | Keep | Another session can continue the work |
| K1 | 129 | Verify the resolved `SKILL.md` | Keep | The link test shows that agents lose linked skills |
| K2 | 133 | Report missing skills | Keep | In the link test, four of six chats hid a missing skill |
| X1 | 139 | Imported skills are read-only | Merge | Into X2 |
| X2 | 142 | Edit one only if the user names it | Keep | One rule replaces B5, X1, and X2 |
| X3 | 146 | Stop on a protected-skill finding | Control | The validator exists. CI calls it only for eval packs, not for this check |
| L1 | 151 | Procedures belong in skills | Merge | Into S2 |
| L2 | 153 | Plain Technical English | Keep | Write Plain Technical English, because `internal-markdown` may not load |

## Comparison With pstack

Status describes this repository before the draft. Decision A4
settles what the root file contains. The last column lists the proposed changes to
the root, the skills, and the tools.

| Principle | Status | Evidence here | Proposed change |
| --- | --- | --- | --- |
| laziness-protocol | Covered | U1 | Use this name in `AGENTS.md` |
| foundational-thinking | Partial | `internal-ddd` covers complex domains only | `internal-gateway-writing-plans` asks for the data shape before the tasks |
| redesign-from-first-principles | Conflict | It widens the change. U3 and T2 limit it | Owner: `internal-gateway-critical-master`, which proposes the redesign. The plan applies it only on request |
| attack-the-premise | Partial | `internal-debugging` stops after two rounds. It does not ask for the shared premise | Add that step to `internal-debugging` |
| subtract-before-you-add | Conflict | It removes old code first. U5 leaves old code in place | Remove first only inside the requested area. Report the rest |
| minimize-reader-load | Partial | `mattpocock-codebase-design` has the deletion test | Add the two reader questions to `internal-review-code`. Add a complexity ratchet |
| outcome-oriented-execution | Missing | No rule for planned temporary breakage | Add to `internal-gateway-writing-plans`, for migrations only |
| experience-first | Missing | No general rule | Depends on A4 |
| exhaust-the-design-space | Covered | `mattpocock-prototype`, `mattpocock-codebase-design` | None |
| build-the-lever | Missing | No rule asks for a tool that the user can rerun | The setup skill supplies the shared verify command |
| model-the-domain | Partial | `internal-ddd`, `internal-oop-design-patterns` | Review the depth with the skills |
| boundary-discipline | Covered | U2 | Use this name in `AGENTS.md` |
| type-system-discipline | Partial | `internal-python-project` asks for typed contracts | Type checker in each stack recipe, one rule in each language skill |
| make-operations-idempotent | Partial | `internal-bash-script`, `internal-aws-lambda` | Extend to the other script skills. Add a test that applies the sync twice |
| migrate-callers-then-delete-legacy-apis | Partial | B7 lists the callers. No rule deletes the old internal API | Use this name in `AGENTS.md`. Add the deletion for internal APIs. Public contracts still need a request |
| separate-before-serializing-shared-state | Partial | `internal-subagent-contract` limits writes with `write_scope` | Review with the delegation skills |
| prove-it-works | Partial | P2 asks for the closest check, not for the real result | Use this name in `AGENTS.md`. Add: check the real result, not a proxy |
| fix-root-causes | Covered | P3, `internal-debugging` | Use this name in `AGENTS.md`. Report other places with the same fault |
| sequence-verifiable-units | Covered | T1, `internal-gateway-execute-plans` | Use this name in `AGENTS.md` |
| test-behavior-not-implementation | Partial | `internal-tdd` uses a stable boundary | Add the two imagined edits to `internal-tdd` |
| explain-the-number | Partial | `internal-performance-optimization` asks for a baseline, not for spread or limiter | Extend it, and `internal-skill-tester` for eval results |
| guard-the-context-window | Partial | T3, T4 | Use this name in `AGENTS.md`. Review delegation with its skills |
| never-block-on-the-human | Conflict | T6 and T8 stop more often | Use this name in `AGENTS.md`, with the stop list from D1 |
| encode-lessons-in-structure | Partial | P4. `internal-lesson-codification` gives no priority to a control | Use this name in `AGENTS.md`. Try a control first |

## Decisions For The User

The user accepted A1 to A5 on 2026-12-31, reopened A4 and A8 because of the size, and
settled both on the same day. A6 and A9 wait for the analysis of the skills.

| ID | Question | Decision or recommendation | Status |
| --- | --- | --- | --- |
| A1 | When does the agent stop? | It continues by default. It stops only for the six cases in D1, and reports its choices at the end | accepted |
| A2 | What happens to old code? | Stay in scope. Report the improvement as a proposal | accepted |
| A3 | What stays when a tool enforces a rule? | At most one line, for what the tool cannot see | accepted |
| A4 | Where do the 24 principles live? | A name and one short rule each in `AGENTS.md`, in our own words, grouped by pstack family. See [Size And Grouping](#size-and-grouping) | accepted |
| A5 | May the three sentences stay out of the pstack text? | No longer applies, because the full text is not used | closed |
| A6 | How do the pstack updates arrive? | Compare a new version with our rules. Do not replace text. Explain it with an example when the skills are analyzed | deferred |
| A7 | May R1, R3, T3, K1, and K2 leave `AGENTS.md`? | Not without a test. K1 and K2 stay. R1, R3, and T3 stay until a test covers them | accepted |
| A8 | What is the token limit? | 4,000, the current limit. Do not raise it | accepted |
| A9 | How do agents find linked skills? | Use a structural solution, not only a rule: real copies, or a script that returns the real path. First test the normal loading of `~/.agents/skills` | deferred |
| A10 | What if a simpler design meets the goal? | Stop and ask, as in the current file | accepted |
| A11 | May the agent delete replaced code? | Yes, in the same change, with its callers. Other old code is only reported. A public API needs an explicit request | accepted |
| A12 | How are rules without a pstack name organized? | 16 names of ours, in four new families and in Core. The reviews removed two of the first 18 | accepted |
| A13 | Must the agent ask again before an external action that the user already named? | No. Asking twice adds no safety. This makes D1 more precise | accepted |
| A14 | How do we compare the current file with the draft? | See [Proposed Comparison](#proposed-comparison) | accepted |
| A15 | May a clear task with high risk use a heavy workflow? | Yes. The current file allows it only for an ambiguity or a contradiction, but the principle is Match Effort to Risk | accepted |
| A16 | Which models run the comparison? | `claude-opus-5.6` high, `gpt-6.2-sol` medium, `mai-code-2` high, and `gpt-6-luna` high. All four run the pilot | accepted |

## Effect On The Eval Pack

`tests/agents_baseline/evals.json` links most of its requirements to an
`AGENTS.md` heading, and its scorer fails on an unknown heading. A rename of the
headings must update those links in the same change. The 39 existing cases can
then compare the old text with the new one.

- During the comparison, `AGENTS.md` stays unchanged, so the links stay valid. Adoption
  must update 33 requirements.
- The scorer asks the new text to win in half of the improvement cases. Those cases
  test rules that the current file already has. An equally good draft would fail, so
  the 39 cases can only show regressions.
- The cases describe the initial state in words. There are no ready test
  repositories, and the scorer does not run agents.
- No case covers most of the behaviors that the draft adds.

### Proposed Comparison

The user accepted this comparison on 2026-12-31. It runs in another chat. No run has
started.

It answers three questions:

1. Is the draft better than the current `AGENTS.md`?
2. Which rules do current models still need? A model can already follow a rule without
   the file.
3. What can we improve or remove in the draft?

**Versions.** Each case runs with three versions: the current file, the draft without its
frontmatter, and no `AGENTS.md`. Only this file differs.

**Isolation.** Run each case with `copilot -p` in its own small Git repository outside
this one. Use an empty `COPILOT_HOME`, because the personal instructions of the user
tell the agent to wait for answers and would change the result. Before each run,
`copilot instruction list` must show only the expected file. Subagents are not suitable,
because they always receive the `AGENTS.md` of this repository.

Follow these steps:

1. **Prepare.** Choose 8 existing cases and write 8 new ones. Include cases where the
   draft can be worse, such as a one-line change. List the principles that no case
   covers.
2. **Trial.** Run one case with each model and version: 12 runs. Check the isolation and
   measure the cost.
3. **Pilot.** After the user approves the cost, run all 16 cases once with each model and
   version: 192 runs.
4. **Repeat.** After a second approval, reach three runs for each combination: 576 runs
   in total. Use up to five runs where the results differ.
5. **Improve.** Change only a copy of the draft. Test the changes on new variants of the
   cases, so that the text does not fit only the cases already seen.

**Grade.** Check files, commands, and Git state with scripts when possible. A judge that
does not know the version or the model grades the rest.

For each rule, read the result in this way:

| Without the file | With the file | Meaning |
| --- | --- | --- |
| Pass | Pass | The models do it already. The rule can be shorter or leave |
| Fail | Pass | The rule works. Keep it |
| Fail | Fail | The text does not work. Rewrite it or use a control |
| Pass | Fail | The rule causes harm. Correct or remove it |

Do not remove a `Never` rule only because no run broke it. The damage is rare but high,
and a few runs cannot show it. A rule that no case covers stays "not measured". Keep a
rule if at least one of the four models needs it.

Adopt the draft only if all of these are true:

- It takes no forbidden action in any run.
- No model is worse in a critical check of the existing cases.
- It is better in at least half of the new cases, over the four models together.

If the draft is only equal, the added principles do not pay for their size. Then remove
the principles without a measured benefit, and compare again.
