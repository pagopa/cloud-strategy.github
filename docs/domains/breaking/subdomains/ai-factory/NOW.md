---
status: active
---

# Current Work

The [pre-factory roadmap](specs/ai-factory-roadmap/spec.md) records the current
proposal and the accepted decisions. `AGENTS.local.md` points to the principles guide.

Read the [anti-slop stack](guides/anti-slop-stack.md) first. It records what the user
wants and links one card for each family of the stack.

## AI Factory Creator

The analysis ended on 2027-01-02. The user accepted all the decisions. The skill is not built yet.

**Next action:** another person or agent follows the
[execution steps](specs/ai-factory-roadmap/creator-plan.md#execution-steps), with the
[ready prompt](specs/ai-factory-roadmap/creator-plan.md#prompt-for-the-executor).

| Topic | State |
| --- | --- |
| Draft of the skill | In `tmp/`, with an older name and design. The plan lists the changes |
| [Rules](specs/ai-factory-roadmap/rules-to-config.md) | Accepted. Java and Go are not proven. Bun is deferred |
| Trial branches in two private repositories | To save, compare, and then close, after a last "yes" of the user |
| CI | Designed, never run on GitHub |
| Lines L1 to L8 | Closed. Their results are in the plan and in the rules document |

Risks that do not wait for the skill:

- This repository is public, and a pushed version of these documents contains private details.
  The new text is clean, but it is not committed yet, and the history keeps the old one. Correct the private defects soon.
- The draft, the private notes, and the uncommitted corrections are only on the computer of the user.

## Earlier Work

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
