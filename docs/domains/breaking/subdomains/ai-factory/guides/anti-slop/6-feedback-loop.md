# 6. Feedback Loop

**Slop it stops.** Controls that exist but do not run, or run too late.

**Question.** Can the agent see the same result as CI, quickly, without asking a person?

## Pieces

| Piece | Use it when | Must fail | Must pass | Here |
| --- | --- | --- | --- | --- |
| Required checks in CI | More than one person or agent can merge | A pull request with a deliberate violation cannot merge | The same pull request after the fix | CI runs. No check is required on `main` |
| One command for the agent, the user, and CI | A check exists in CI | The same violation fails locally and in CI | Both are green on the same commit | Not found |
| Local hook, such as pre-commit | A fast check can stop an error before the commit | A staged violation | A clean commit | Present |
| Hermetic and reproducible build | The result must not depend on the computer | An undeclared input | Same input, same result | Python dependencies are locked. The rest is not assessed |
| Isolated environment | An attempt can touch real data | An attempt to reach real data | The same work on test data | Not assessed |
| Fast tests | The agent works in many small steps | A loop that is too slow to run at each change | The result arrives within the agreed time | Present. Times are in the [baseline](../../specs/ai-factory-roadmap/spec.md#baseline) |
| Evals | A rule, a skill, or a prompt stays as prose | Same result with and without the text | A clear and repeated gain | Present for part of the internal skills. See the [baseline](../../specs/ai-factory-roadmap/spec.md#baseline) |

A hook helps only the person who installed it. CI also covers a colleague who does not
use our skills.

## Tool Or Skill

| Goes to a tool | Stays in a skill |
| --- | --- |
| Which checks run, and in which order | When a blocked check is not a defect in the code |
| Whether the required checks are green | Whether the change is what we need |

## Setup Skill

Proposal, decisions D14 and D17: it installs and proves this family in each repository.
On the computer it only installs the tools. Evals stay with `internal-skill-tester`.

## Source And Open Points

- Source: sections 4.5, 7.4, 8.3, and 8.5. The local hook is the user's requirement.
- Open: the owner of the shared `.pre-commit-config.yaml`. See the
  [conflicts](../../specs/ai-factory-roadmap/setup-skill.md#conflicts-to-resolve).
- Open: required checks on `main` (D4).
