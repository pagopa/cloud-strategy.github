# 7. Agent Judgment

**Slop it stops.** A choice that is formally correct and still wrong for this case.

**Question.** After the other six families, what can still only be judged? Lauren limits
rules, skills, prompts, and code review to "things no tool above can decide".

## Pieces

An installed control needs a bad case and a valid case. Prose needs an eval.

| Piece | Use it when | Delete it when | Keep it when | Here |
| --- | --- | --- | --- | --- |
| Rule in `AGENTS.md` | It applies to each task | A tool enforces it, or the eval shows no gain | It is short and the eval shows a gain | Separate line of work, see [current work](../../NOW.md) |
| Skill | A repeated procedure needs choices | A script or one command is enough | It has a trigger, stop conditions, and evidence to return | 54 internal skills. The split is not done |
| Verification skill | A person uses the product | A script covers the full path | The agent must choose the path and read the result | Not assessed |
| Agent review | A tool cannot decide the question | It repeats what lint or tests check | It runs the code and adds evidence | Not assessed |

"Delete" always waits for the condition in decision D16, which is open.

## What Stays

Examples of judgment that no tool replaces:

- Which proof fits this risk.
- Whether the acceptance criterion covers the real need.
- Whether two pieces of code are the same rule or only look the same.
- Where a boundary belongs.
- Whether a new expected output is correct.

## Prove It

1. Fix the tasks, the measure, and the rule for deletion before the test.
2. Run the same tasks with and without one instruction, several times.
3. Use a judge that does not know which version made the result.
4. Include a task where the skill must stay inactive.
5. Keep the text only if the gain repeats.

`internal-skill-tester` runs evals for skills.

## Setup Skill

It changes no skill. The
[plan for the skills](../../specs/ai-factory-roadmap/skills-split.md) owns the split.

## Source And Open Points

- Source: sections 6.3, 7.3, and 7.4.
- Open: decisions D15 and D16.
- Open: what our review skills keep. Lauren considers agent reviews without a run or a
  deterministic check mostly a waste of tokens
  ([post, 2026-11-03](https://x.com/poteto/status/2117437607940681849)).
