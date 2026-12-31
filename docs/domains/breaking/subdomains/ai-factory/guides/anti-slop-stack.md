# Anti-Slop Stack

Start here. This guide records what the user wants, the idea behind it, and an index
of the pieces, so that the user does not have to explain them again.

| You need | Read |
| --- | --- |
| The intent and the idea | This page |
| One family of the stack | Its [card](#the-seven-cards) |
| How to install the controls | [Setup skill](../specs/ai-factory-roadmap/setup-skill.md) |
| How to reduce the skills | [Plan for the skills](../specs/ai-factory-roadmap/skills-split.md) |
| Phases and decisions | [Roadmap](../specs/ai-factory-roadmap/spec.md) |
| The effect of each source section | [Section map](../specs/ai-factory-roadmap/section-map.md) |

## What The User Wants

The user stated these points on 2026-12-31.

- **Purpose.** Put in place the whole stack of Lauren Tan, to prevent AI slop.
- **Split.** Static analysis and verification do what they can decide. Skills keep
  only the prose, for what those two cannot decide.
- **Source of the controls.** Many rules inside the current skills can become static
  rules with a result that a tool can check.
- **Setup skill.** The idea is one skill that prepares the environment, both global
  and for each repository: pre-commit, other tools, and the rules and policies of each
  language that the user names.
- **Skills do not know.** The skills must not know that the controls exist.
- **First step.** The user wants a stack that verifies, not a skill about verification:
  first pre-commit, tool rules, and policies for static analysis, then CI with the test
  tools and the expected rules.
- **Order.** Analyze the setup skill and the change to the skills before the rest of
  this subdomain. Whether the setup skill is valid is part of the analysis.

## The Core Idea

Slop comes back when a person must catch it. Each error that repeats must become
impossible, or a tool must catch it. When the agent makes a mistake, use the first
answer that works
([post, 2026-08-16](https://x.com/poteto/status/2089067865098113024)):

1. Change the architecture or the data structure, so that the mistake cannot occur.
2. Add a lint rule or a test, so that CI catches it.
3. Write a skill or a rule.
4. Let a person find it in review.

The stack is an inverted pyramid. Most effort goes to the top.

| Layer | What it does | Why it is here |
| --- | --- | --- |
| 1. Codebase shape | Makes the right change the easy change | The agent copies what it finds |
| 2. Static analysis | Finds the error before anything runs | It costs no tokens and gives the same answer each time |
| 3. Verification | Runs or models the product and looks at the result | A green check does not prove the real behavior |
| 4. Prose | Guides the judgment that no tool can make | It costs tokens in each session, and the agent can ignore it |
| 5. Human review | Decides if this is what we need | It does not scale |

## The Seven Cards

The families come from the
[post of 2026-12-07](https://x.com/poteto/status/2130046873268334977). Each card can be
read alone.

| Card | Question that it answers |
| --- | --- |
| [1. Codebase shape](anti-slop/1-codebase-shape.md) | Can the wrong change become impossible? |
| [2. Static analysis](anti-slop/2-static-analysis.md) | Can a tool decide this before anything runs? |
| [3. Testing](anti-slop/3-testing.md) | Which defect would leave this test green? |
| [4. Formal methods](anti-slop/4-formal-methods.md) | Does the risk justify a model? |
| [5. Runtime](anti-slop/5-runtime.md) | What can we know only when the system runs? |
| [6. Feedback loop](anti-slop/6-feedback-loop.md) | Does the agent see the same result as CI? |
| [7. Agent judgment](anti-slop/7-agent-judgment.md) | What can still only be judged? |

### How To Use A Card

1. Start from a real error or from one claim in a skill.
2. Look for the card that can decide it. Prefer a structural fix (card 1), then a
   control (cards 2 to 5), then prose (card 7). Card 6 makes each control run.
3. Take the piece whose `Use it when` applies. If none applies, record why.
4. Prove the control on the bad case (`Must fail`) and on the valid case (`Must pass`).
5. Fill in the
   [control record](../specs/ai-factory-roadmap/setup-skill.md#control-record). Only
   then look at the prose.

During the analysis, use the cards to classify and to propose. Steps 4 and 5 start only
when the user ends the analysis.

Most examples come from the AI-DLC source. Some cases are our own completion of its
examples. The column `Use it when` and the split between tool and skill are proposals.

### State In The `Here` Column

The state refers to this repository on 2026-12-31.

| Value | Meaning |
| --- | --- |
| Present | Configured and used |
| Tried | Run once as an experiment. Not configured |
| Not found | A text search of configuration and Python files found nothing |
| Not assessed | Nobody has checked. It can exist |

## Order Of Work

Two orders exist, and they answer different questions.

- **Where the value is.** Codebase first, then static analysis, verification, prose,
  and human review.
- **Where to start.** Give the agent a way to check its own work: "start here"
  ([post, 2026-10-12](https://x.com/poteto/status/2109436202554372476)). Then turn each
  repeated error into a constraint.

For old code, first add a lint rule that blocks new uses of the old pattern. Then
rewrite the old uses
([post, 2026-10-14](https://x.com/poteto/status/2110161793331208527)). Do not automate
the start of the work before the loop produces good results
([interview, 26:19](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=1579s)).

## Limits Of The Sources

- Lauren's examples are mostly applications in TypeScript. The material read here has
  no recipe for Terraform, Bash, Python, or Java. Those recipes are our own design.
- The material read here has no global setup of a computer. That part is the
  user's idea. She mentions hooks only as one way to encode a lesson.
- She uses many agents at the same time. The AI-DLC source uses one agent that a
  person starts. The user keeps that model.

## Evidence

Read on 2026-12-31: the full AI-DLC source, the 2026-12-07 post, and the key posts
linked above. An economy agent read the interview transcript. Another one searched
the 2026 posts by keyword. The claims linked here were checked against the original
text. The recorded talks were not watched. The transcript and the post archive stay
in the author's workspace, because they are third-party text and this repository is
public.
