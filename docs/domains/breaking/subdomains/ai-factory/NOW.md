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

The user accepted D7, D19, and D20 to D23 on 2026-12-31. The
[rules and the trial results](specs/ai-factory-roadmap/rules-to-config.md#trial-results)
are ready. The accepted pieces of our own exist only as
[prototypes](specs/ai-factory-roadmap/rules-to-config.md#our-own-tool).

On 2026-12-31 the user changed the direction with D22 and D24 to D27: first the catalog of
rules, then one Python product for the checks that no tool can do, installed first in this
repository. The [selection for Python and Bash](specs/ai-factory-roadmap/rules-to-config.md#rules-selected-from-the-internet)
is ready.

Next: get the user's answer on the second round of `/grill-me`:

- Close the coverage gaps of Ruff, ShellCheck, and pytest in this repository first?
- Start the product with three checks only?
- Keep the product in `tools/` of this repository?
- Correct the real defects in a separate task?

Then continue the catalog with TypeScript, Bun, and Terraform. The steps below wait for these
answers.

1. Add these pieces to the `anti-slop-checks` branches of `cloud-strategy-finops` and
   `eng-aws-authorization-v2`, as configuration and checks only:
   1. The script that proves that a check reads the code. First proof: it must reject
      dependency-cruiser with TypeScript 7.0.2, which reads 0 modules, and accept version
      7.1.2, which reads 42. It must also reject ast-grep without `--no-ignore hidden`,
      which skips `.github/`.
   2. The ast-grep rules, with their examples and that option.
   3. The script that compares old and new errors. The prototype supports Ruff only. First
      ask the user where it runs: today the hooks fail on every old error.
   4. In `eng-aws`, the `layers` contract with `exhaustive = True`, so that a new context
      fails (D23). It is proven on a copy.
2. Ask the user two questions about project code. Do we correct `src/theme.ts` in finops,
   which imports mock data? Does the code shared by the actions of `eng-aws` become a real
   Python package, so that import-linter reads it?
3. Get explicit approval before you change configuration in this repository, or any CI
   file. The finops npm hooks need Node.js, which the current CI image does not install. Then configure the static checks, and after them the test rules in CI (D4). Before
   the Bash tests, solve the
   [conflict about Bats](specs/ai-factory-roadmap/rules-to-config.md#proof-that-the-code-works).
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
