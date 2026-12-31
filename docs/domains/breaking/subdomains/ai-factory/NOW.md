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

On 2026-12-31 the user changed the direction with D22 and D24 to D32: first the catalog of
rules, then one Python product for the checks that no tool can do. The Python and Bash rules
are [applied here](specs/ai-factory-roadmap/rules-to-config.md#applied-here). The
[verification workflow](specs/ai-factory-roadmap/rules-to-config.md#verification-workflow)
explains what runs and when.

Do these steps in order:

1. Get the user's answers. These questions were asked on 2026-12-31 and have no answer:
   - The [GitHub Actions selection](specs/ai-factory-roadmap/rules-to-config.md#github-actions-rules-proposed)
     (D38) and the
     [Terraform selection](specs/ai-factory-roadmap/rules-to-config.md#terraform-rules-proposed)
     (D39). After the yes, apply them in the `eng-aws` trial branch, configuration only.
   - The [Markdown, JSON, and YAML selection](specs/ai-factory-roadmap/rules-to-config.md#markdown-json-and-yaml-rules-proposed)
     (D42). After the yes, apply it in both trial branches, configuration only.
   - The strict check at commit in this repository (D33), described below.
   - The blocked PR title check, described below.
   - The model runs for the change to `local-sync-repos` (D40), with `/internal-skill-tester`.
     The new case is `C-HOOKS-ALIGNMENT`. The old version is in commit `2bdc534`.

   D34 to D37, D40, and D41 are accepted. Create the setup skill only after an explicit yes.
2. Do the accepted project corrections as separate work, not in the trial branches. Not started:
   - finops: the 4 type errors in `check.test.ts` and the December CSV first, because they stop
     the build. Then `src/theme.ts`, which imports mock data.
   - `eng-aws`: make the code shared by the actions a real Python package, so that import-linter
     reads it.
3. Continue the catalog (D25). The
   [missing parts](specs/ai-factory-roadmap/rules-to-config.md#what-each-other-language-needs)
   of each language are listed. GitHub Actions, Terraform, Markdown, JSON, and YAML are
   measured. Next: Dockerfile, Java, and Go, tried on temporary copies of the user's clones.
4. Configure CI (D4), with one parallel job for each tool (D37). The finops npm
   hooks need Node.js, which the current CI image does not install. Get explicit approval before you change a CI file.

These questions are open. Ask the postponed ones again at the stated moment:

- **Strict check at commit in this repository (D33).** Asked again on 2026-12-31. Do not change
  `.pre-commit-config.yaml` before the answer. `local-sync-repos` no longer copies it, so a change
  here does not reach the other repositories.
- **Leftover workflow in finops.** Removed, with `README copy.md`, in
  `pagopa/cloud-strategy-finops#12`, which waits for the user's review. `aws-cost-report.yml`
  stays for now.
- **Blocked PR title check.** Since 2026-12-02 GitHub blocks `pull_request_target` by default in
  affected public repositories. Seven of ours use it, this one included. Recommendation: use
  `pull_request`. It is a CI change, so it needs a yes.
- **Comparison of old and new errors (D7).** Ask when a repository with many old errors
  receives the rules. Checkov has its own comparison. The prototype supports Ruff only.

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
this line of work in another chat.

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

Then analyze the internal skills, gateways first. Do not start phase P0 until the
user ends the analysis.
