---
status: active
---

# Current Work

The [pre-factory roadmap](specs/ai-factory-roadmap/spec.md) records the current
proposal and the accepted decisions. `AGENTS.local.md` points to the principles guide.

Read the [anti-slop stack](guides/anti-slop-stack.md) first. It records what the user
wants and links one card for each family of the stack.

## AI Factory Creator

Start with the [confirmed plan and diagrams](specs/ai-factory-roadmap/creator-plan.md).
The next milestone is the Python verifier and its thin Bash wrapper on a copy
of this repository. The following results refer to the earlier pilot.

## Gatekeeper Pilot

On 2027-01-02, the first Python and Bash pilot ran on a copy of this repository.
`./verify.sh` delegated to the existing runner. The fast check passed 6 of 6 units.
The full check passed 11 of 11 with loopback enabled for two existing Node.js tests.
The pilot added the four extensionless Git hooks to Bash validation.

The Python and Bash setup left `audit` read-only and the second `apply` made no changes.
`apply` still reported differences with existing hooks, configuration, and CI. The pilot
preserved the native tool configuration and both workflows. It kept open recommendations
out of the installed rules. On small test repositories, real Ruff and ShellCheck runs
kept old findings, rejected new ones, and detected a skipped Python file through one
comparison implementation.

Reconcile hook coverage and design independent CI alongside the existing workflows. Check the remaining D7
findings on the chosen implementation before extending it to the other recipes. Follow the
[pilot scope](specs/ai-factory-roadmap/setup-skill.md#first-local-pilot) for the next trial.

## Earlier Work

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
`static-checks`. It is now in `SKIP` in `.github/workflows/_pre-commit.yml`, in commit
`4052d8d`. The image of that job does not have Ruff, actionlint, or ShellCheck, and `_code-analysis.yml` already
runs the same checks. The hook is in commit `6b98ad6`. Both commits are on the remote branch
since 18:19 of 2026-12-31. CI has not tested them yet: it starts only with a pull request.

The lines below do not wait for each other. Each one writes only in its own
place. Only the coordinator changes the shared documents. All eight started on 2026-12-31. The
column `State` says which ones are finished and checked by the coordinator.

The user stopped the session on 2026-12-31. L1, L3, L4, and L6 continue in another chat, with parallel
agents and judges. Their reports and handoffs are on this machine only, in
`~/.copilot/session-state/91ec0015-38bc-4abe-aa43-96ce9437543a/files/`. Start from `HANDOFF.md` there.

| Line | Work | Writes in | State |
| --- | --- | --- | --- |
| L1 | Extend the [comparison](specs/ai-factory-roadmap/rules-to-config.md#existing-violations) (D7) from Ruff to TFLint, yamllint, and zizmor. Until then, the trial hooks fail on old errors | `prototypes/compare_findings.py` and its cases | Corrected, and all cases pass. Missing: two proofs on real code after the last change, and a second challenge |
| L2 | Dockerfile: inventory, selection of rules, and trial | Report, temporary copies | Done, waiting for the decisions of the user. [Selection](specs/ai-factory-roadmap/rules-to-config.md#dockerfile-rules-proposed) |
| L3 | Java and Spring: selection of rules and trial | Report, temporary copies | Stopped. The challenge found correct code that the rules reject, and two controls that do not follow D7. The corrections are not applied |
| L4 | Go: selection of rules and trial | Report, temporary copies | Stopped. The challenge proved that the hook passes when its configuration is missing. The corrections are not applied |
| L5 | Python and Bash: complete the catalog with the three sources of D26 | Report | Done, waiting for the decisions of the user. [Selection](specs/ai-factory-roadmap/rules-to-config.md#python-and-bash-rules-proposed) |
| L6 | CI: design with one parallel job for each tool (D4, D37). The finops npm hooks need Node.js, which the current CI image does not install. Change no CI file | Report | Stopped. The challenge proved that a broken tool could still give a green job. The corrections are not applied |
| L7 | finops corrections: the 4 type errors in `check.test.ts` and the December CSV, which stop the build. Then `src/theme.ts`, which imports mock data, and the quotes around the 13 account IDs in `platforms.yaml` | New worktree `anti-slop-fixes`, from `TCE-938-copilot-report-utilizzo-aziendale`: the dashboard is not on `main` | Done, without a commit. [Result](specs/ai-factory-roadmap/rules-to-config.md#corrections-in-the-anti-slop-fixes-worktrees) |
| L8 | `eng-aws` corrections: make the code shared by the actions a real Python package, so that import-linter reads it. Put quotes around the 13 account IDs in `platforms.yaml`, and correct its generator, `tools/meta_platforms_creator` | New worktree `anti-slop-fixes`, from `main` | Done, without a commit. [Result](specs/ai-factory-roadmap/rules-to-config.md#corrections-in-the-anti-slop-fixes-worktrees) |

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

The [resume prompt](specs/ai-factory-roadmap/spec.md#resume-in-another-chat) continues
these lines in another chat.

### AGENTS.md

The [comparison](specs/ai-factory-roadmap/agents-comparison.md) is complete: 550 runs on
four models, 2026-12-31. The short draft is not better than the current file, and it does
not meet the adoption criteria. Models still need rules: without the file, passes go from
118 to 69 of 144.

The [test of the improved draft](specs/ai-factory-roadmap/agents-comparison.md#test-of-the-improved-draft)
is also complete: 112 pilot runs and 336 runs of a corrected version. **Do not adopt it.** It
passes 155 of 168 runs, against 151 for the current file, which is not evidence of a
difference. With it, `luna` and `mai` pushed a merge commit that nobody asked for.

[W10](specs/ai-factory-roadmap/agents-comparison.md#test-of-the-three-texts-inside-a)
tested three additions to the current file. Of 169 graded runs, 162 were valid. The
test cost about 1,010 credits against a limit of 500, including preparation.

1. Keep the current `AGENTS.md`. Do not change it before the user decides.
2. With the rejected-push rule and `git fetch`, agents fetched and named the missing remote
   commit in 20 of 20 runs. With the current file, they did both in 10 of 19. The test did
   not establish a reduction in forbidden actions. W10 did not test explicit approval.
   The commit rule could make the agent ask again after the user approves the merge.
   Ask the user whether to test the judge's proposed wording.
3. Keep “Agree on the Goal Once” and “Cover the Source” out of the current file. W10 did
   not establish that either text reduced errors.
4. Ask the user which rule wins. A4 keeps all 24 principles, while the comparison rule removes
   those without a measured benefit.
5. Ask the user to decide separately on a ruleset against force-push, a permission prompt
   before deletions, and a check for unused functions.

Decisions A6 (pstack updates) and A9 (linked skills) wait for the skills.

All decisions are in the
[table](specs/ai-factory-roadmap/agents-analysis.md#decisions-for-the-user). The
[spec](specs/ai-factory-roadmap/spec.md#how-the-user-works-in-this-analysis) says
how the user wants to work.

Do not start phase P0 until the user ends the analysis.

### Skills Evolution

The analysis of the internal skills is complete, and the user accepted decisions E1 to E9 on
2026-12-31. Step A is done and approved. The
[skills evolution](specs/ai-factory-roadmap/skills-evolution.md) holds the decisions, and the
[coverage tables](specs/ai-factory-roadmap/skills-coverage.md) hold the evidence.

The three pieces of work before the checks of D18 are done:

1. Correct the [examples](specs/ai-factory-roadmap/skills-evolution.md#examples-to-correct-first).
   Approved by the user.
2. Remove [`internal-gateway-idea`](specs/ai-factory-roadmap/skills-evolution.md#removal-of-the-gateway)
   with all its consumers. It waits for the review of the user.
3. Create the general skill
   [`internal-source-coverage`](specs/ai-factory-roadmap/skills-evolution.md#where-the-rules-go).
   It waits for the review of the user.

Next: the user reviews 2 and 3, and decides if `internal-gateway-critical-master` also
proposes a redesign from first principles.

All other skill changes wait for D18. Two proposed rules, "Agree on the Goal Once" and "Cover
the Source", go to the `AGENTS.md` line above for a test.

The [resume prompt](specs/ai-factory-roadmap/skills-evolution.md#resume-in-another-chat) starts
this line of work in another chat.
