---
status: proposed
---

# Plan For The Skills

This document says how the skills give space to static analysis and verification. It
is a proposal. No skill has changed. The [roadmap](spec.md#decisions) owns decisions
D15 and D16, which wait until the checks exist (D18).

## Aim

The user wants the tools to decide what they can decide. The skills keep only the
prose for the rest, and they do not know that the controls exist. One skill is
different by nature: the [setup skill](setup-skill.md) must know the controls, because
it installs them.

## Three Groups

Lauren gives this procedure
([post, 2026-12-03](https://x.com/poteto/status/2128595523787431957)). Put each claim of
a skill in one group:

| Group | Action |
| --- | --- |
| Repeats what code or types already say | Delete it |
| A tool can enforce it | Create the control first, then delete the prose |
| Needs judgment | Keep it if it is short and an eval shows that it helps |

A mixed claim is split. Example from `internal-nodejs`: "If `any` is unavoidable,
justify it." The tool blocks `any` without a justification. The skill keeps how to
judge the justification.

## Procedure For One Skill

1. List the claims of the skill, one for each row.
2. Give each claim a group, and the [card](../../guides/anti-slop-stack.md#the-seven-cards)
   that can decide it.
3. For group 2, fill in a [control record](setup-skill.md#control-record).
4. Delete nothing until the condition in D16 is true for that claim.
5. Compare the full skill with the smaller one on the same tasks, with fixed rules and
   a judge that does not know which version was used.
6. If a deleted claim causes a failure, add a test or a lint rule. Restore prose only
   if no tool can decide it.

Use this table for the list:

| Claim, with its exact words | Group | Card | Control | What stays in the skill |
| --- | --- | --- | --- | --- |

Imported skills are read-only. Report their claims, but do not edit them.

## First Count

About 330 rules in 17 language and infrastructure skills. One pass with economy models
made this count, and nobody has checked it. Use it only to choose where to look.

| Kind of rule | Share |
| --- | --- |
| A static tool can decide it | 13% |
| A run or a test can decide it | 27% |
| Partly a tool, partly judgment | 23% |
| Judgment only | 36% |

If the count is correct, static analysis alone covers few rules, and tests matter more.
The count does not measure how much text can go: rules have different lengths, and a
mixed rule keeps its judgment part.

## Main Risk

The skills are shared. A rule deleted here disappears in every repository at once. The
controls arrive one repository at a time. A rule deleted too early leaves some
repositories with no protection.

## Open Questions

- D15: what a skill can say about verification, if it must not know the controls.
- D16: when a rule can leave a skill.
- Which language comes first. This depends on D14 and D16.
- What the review skills keep. See [agent judgment](../../guides/anti-slop/7-agent-judgment.md).
