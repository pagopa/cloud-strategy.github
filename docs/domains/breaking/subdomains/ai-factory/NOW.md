---
status: active
---

# Current Work

The [pre-factory roadmap](specs/ai-factory-roadmap/spec.md) is proposed. The
source is imported and mapped. No `AGENTS.md` rule or workflow has changed. Some skill
scripts have small lint corrections, and one has a defect fix. `AGENTS.local.md` now points to
the principles guide.

Read the [anti-slop stack](guides/anti-slop-stack.md) first. It records what the user
wants and links one card for each family of the stack.

## Next Action

Three lines of work are open. On 2026-12-31 the user asked to start with the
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

On 2026-12-31 the user changed the direction with D22 and D24 to D32: first the catalog of
rules, then one Python product for the checks that no tool can do. The Python and Bash rules
are [applied here](specs/ai-factory-roadmap/rules-to-config.md#applied-here). The
[verification workflow](specs/ai-factory-roadmap/rules-to-config.md#verification-workflow)
explains what runs and when.

On 2026-12-31 the user asked to continue in parallel, and accepted that CI skips the hook
`static-checks`. It is now in `SKIP` in `.github/workflows/_pre-commit.yml`, without a commit. The
image of that job does not have Ruff, actionlint, or ShellCheck, and `_code-analysis.yml` already
runs the same checks. The hook is in the local commit `6b98ad6`: push it only together with this
change, and only when the user asks.

The lines below do not wait for each other. Each one writes only in its own
place. Only the coordinator changes the shared documents. All eight started on 2026-12-31. The
column `State` says which ones are finished and checked by the coordinator.

| Line | Work | Writes in | State |
| --- | --- | --- | --- |
| L1 | Extend the [comparison](specs/ai-factory-roadmap/rules-to-config.md#existing-violations) (D7) from Ruff to TFLint, yamllint, and zizmor. Until then, the trial hooks fail on old errors | `prototypes/compare_findings.py` and its cases | Running |
| L2 | Dockerfile: inventory, selection of rules, and trial | Report, temporary copies | Running |
| L3 | Java and Spring: selection of rules and trial | Report, temporary copies | Running |
| L4 | Go: selection of rules and trial | Report, temporary copies | Running |
| L5 | Python and Bash: complete the catalog with the three sources of D26 | Report | Running |
| L6 | CI: design with one parallel job for each tool (D4, D37). The finops npm hooks need Node.js, which the current CI image does not install. Change no CI file | Report | Running |
| L7 | finops corrections: the 4 type errors in `check.test.ts` and the December CSV, which stop the build. Then `src/theme.ts`, which imports mock data, and the quotes around the 13 account IDs in `platforms.yaml` | New worktree `anti-slop-fixes`, from `TCE-938-copilot-report-utilizzo-aziendale`: the dashboard is not on `main` | Done, without a commit. [Result](specs/ai-factory-roadmap/rules-to-config.md#corrections-in-the-anti-slop-fixes-worktrees) |
| L8 | `eng-aws` corrections: make the code shared by the actions a real Python package, so that import-linter reads it. Put quotes around the 13 account IDs in `platforms.yaml`, and correct its generator, `tools/meta_platforms_creator` | New worktree `anti-slop-fixes`, from `main` | Running |

When the lines end, ask the user in one round about the selections of L2 to L5 and the design of
L6. Then write the proof that a tool read every file, the first check of the product. Create the
setup skill, or change CI, only after an explicit yes.

These questions are open. Ask the postponed ones again at the stated moment:

- **Leftover workflow in finops.** Removed, with `README copy.md`, in
  `pagopa/cloud-strategy-finops#12`, which waits for the user's review. `aws-cost-report.yml`
  stays for now.
- **Blocked PR title check.** Postponed by the user on 2026-12-31. Since 2026-12-02 GitHub blocks
  `pull_request_target` by default in affected public repositories. Seven of ours use it, this one included. Recommendation: use
  `pull_request`. It is a CI change, so it needs a yes.

The change to `local-sync-repos` (D40) passed its model runs on 2026-12-31: `improved` and
`compatible` on both models, with one case, one repeat, and no unseen case.

These older pieces are proven, but they are not in the trial branches:

- The ast-grep rules with their examples, and the option `--no-ignore hidden`.
- In `eng-aws`, the `layers` contract with `exhaustive = True` (D23), proven on a copy.
- The proof that a check reads the code. It must reject dependency-cruiser with TypeScript
  7.0.2, which reads 0 modules, and accept version 7.1.2. It is now the first check of the
  product.

Before the Bash tests, solve the
[conflict about Bats](specs/ai-factory-roadmap/rules-to-config.md#proof-that-the-code-works).
Return to D13, D14, and D17 when the first configuration works. D15 and D16 follow.

The [resume prompt](specs/ai-factory-roadmap/spec.md#resume-in-another-chat) starts
these parallel lines in another chat.

### AGENTS.md

The [comparison](specs/ai-factory-roadmap/agents-comparison.md) is complete: 550 runs on
four models, 2026-12-31. The short draft is not better than the current file, and it does
not meet the adoption criteria. Models still need rules: without the file, passes go from
118 to 69 of 144.

1. Ask the user to review the [improved draft](specs/ai-factory-roadmap/agents-draft-v2.md).
   It is shorter than the current file, but nobody has tested it.
2. Ask the user which rule wins: A4 keeps all 24 principles, but the comparison rule removes
   those without a measured benefit.
3. Ask for approval of the
   [test](specs/ai-factory-roadmap/agents-comparison.md#proposed-test-of-the-improved-draft):
   a pilot of about 750 credits, on new variants of the cases.
4. Do not change `AGENTS.md` before the user decides the adoption.

Decisions A6 (pstack updates) and A9 (linked skills) wait for the skills.

All decisions are in the
[table](specs/ai-factory-roadmap/agents-analysis.md#decisions-for-the-user). The
[spec](specs/ai-factory-roadmap/spec.md#how-the-user-works-in-this-analysis) says
how the user wants to work.

Do not start phase P0 until the user ends the analysis.

### Skills Evolution

The analysis of the internal skills is complete, and the user accepted decisions E1 to E9 on
2026-12-31. Only the five examples of step A have changed. The
[skills evolution](specs/ai-factory-roadmap/skills-evolution.md) holds the decisions, and the
[coverage tables](specs/ai-factory-roadmap/skills-coverage.md) hold the evidence.

The user accepted three pieces of work before the checks of D18. Do one, show the result, and
wait for the review:

1. Correct the [examples](specs/ai-factory-roadmap/skills-evolution.md#examples-to-correct-first).
   Done on 2026-12-31, not committed. The next action is the review of the user.
2. Remove [`internal-gateway-idea`](specs/ai-factory-roadmap/skills-evolution.md#removal-of-the-gateway)
   with all its consumers.
3. Create the [general skill](specs/ai-factory-roadmap/skills-evolution.md#where-the-rules-go) for
   the coverage of a source.

All other skill changes wait for D18. Two proposed rules, "Agree on the Goal Once" and "Cover
the Source", go to the `AGENTS.md` line above for a test.

The [resume prompt](specs/ai-factory-roadmap/skills-evolution.md#resume-in-another-chat) starts
this line of work in another chat.
