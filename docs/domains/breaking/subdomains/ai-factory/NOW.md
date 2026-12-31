---
status: active
---

# Current Work

The [pre-factory roadmap](specs/ai-factory-roadmap/spec.md) is proposed. The
source is imported and mapped. No skill, `AGENTS.md` rule, or workflow has
changed. `AGENTS.local.md` now points to the principles guide.

Read the [anti-slop stack](guides/anti-slop-stack.md) first. It records what the user
wants and links one card for each family of the stack.

## Next Action

Two lines of work are open. On 2026-12-31 the user asked to start with the
checks.

### Setup Skill And Skills

The documentation is divided and ready to use. The proposals are the
[setup skill](specs/ai-factory-roadmap/setup-skill.md) and the
[plan for the skills](specs/ai-factory-roadmap/skills-split.md).

The user decided the order (D18): static analysis checks first, then CI for
verification. The text of the skills comes later.

1. The user accepted D19 on 2026-12-31. The
   [rules and the trial results](specs/ai-factory-roadmap/rules-to-config.md#trial-results)
   are ready. The user reviews the `anti-slop-checks` branches of
   `cloud-strategy-finops` and `eng-aws-authorization-v2`.
2. Get the user's answer on existing errors (D7), complexity limits, and the order of the
   arguments in Terraform variables. See the
   [decisions](specs/ai-factory-roadmap/spec.md#decisions).
3. Get explicit approval before you change configuration in this repository, or any CI
   file. Then configure the static checks, and after them the test rules in CI (D4).
4. Return to D13, D14, and D17 when the first configuration works. D15 and D16 follow.

The [resume prompt](specs/ai-factory-roadmap/spec.md#resume-in-another-chat) starts
this line of work in another chat.

### AGENTS.md

1. The user accepted A12 to A16 on 2026-12-31. The
   [short draft](specs/ai-factory-roadmap/agents-draft-short.md) is ready for the test,
   not for adoption.
2. Run the
   [comparison](specs/ai-factory-roadmap/agents-analysis.md#proposed-comparison) in
   another chat: current file, draft, and no file, on four models. Ask for approval of
   the cost before the pilot.
3. Ask the user whether to adopt it. Do not change `AGENTS.md` before that.

Decisions A6 (pstack updates) and A9 (linked skills) wait for the skills.

All decisions are in the
[table](specs/ai-factory-roadmap/agents-analysis.md#decisions-for-the-user). The
[spec](specs/ai-factory-roadmap/spec.md#how-the-user-works-in-this-analysis) says
how the user wants to work.

Then analyze the internal skills, gateways first. Do not start phase P0 until the
user ends the analysis.
