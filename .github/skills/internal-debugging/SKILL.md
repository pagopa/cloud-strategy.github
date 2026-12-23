---
name: internal-debugging
description: Use when a bug, test, build, validator, sync, workflow, or catalog-drift failure needs a reproducible root-cause diagnosis before a fix. Use /mattpocock-diagnosing-bugs for optional technique depth, and route measured slowness or throughput to /internal-performance-optimization.
---

# Internal Debugging

Find the root cause of a failure with a command that reproduces it, before any
fix. This skill is the repository-owned owner for root-cause diagnosis. The
baseline below is self-contained and applies on its own.

When an unexpected failure appears, stop adjacent work, preserve the current
evidence, and diagnose that failure before resuming unrelated changes.

## When to use

- A test, build, validator, script, sync run, or workflow is failing.
- The user reports a bug, unexpected behavior, or inconsistent output.
- A catalog refresh, generated inventory, or governance check drifted from its
  expected result.
- A review finding needs a reproducible failure loop before the fix is safe.

## When not to use

- If slowness or throughput is the primary problem and a measurable performance
  question exists, use `/internal-performance-optimization`.
- If the main job is test-first delivery of new executable behavior, not
  diagnosing a current failure, use `/internal-tdd`.
- If the task is a Markdown-only, prompt-only, agent-only, or governance prose
  edit, do not force this skill onto it unless a validator or generated artifact
  is actually failing.

## Referenced skills

This index lists every other skill that this file asks the agent to load,
route to, or delegate to. Load only the owner that the active diagnosis, next
claim, or validated handoff needs.

- `mattpocock-diagnosing-bugs`, called the *core* here: optional depth for
  loop construction, tightening, flaky-rate raising, minimisation,
  instrumentation, seam analysis, and post-mortem.
- `internal-performance-optimization`: owner when measured slowness or
  throughput is primary.
- `internal-tdd`: regression-test workflow when a correct seam exists.
- `superpowers-verification-before-completion`: optional evidence gate before
  a fixed claim.
- Runtime-specific internal skills: language, workflow, Terraform, GitHub
  Actions, or script owners for idiomatic fixes and validation.

## Repository overrides

When the core text conflicts with this file, follow this file regardless of
load order. This file cannot govern a session that loads the core without this
skill.

- **Commits:** create no commit unless the user explicitly asks for one. If a
  hypothesis is confirmed, state it as the winning hypothesis in the final report
  instead of a commit or PR message.
- **Performance:** route measured slowness or throughput to
  `/internal-performance-optimization` instead of the core performance branch.
- **Context:** read `CONTEXT-MAP.md`, the `CONTEXT.md` files it links, `docs/`,
  and `docs/adr/` instead of `GLOSSARY.md`.
- **Architecture follow-ups:** report them as findings. Hand off only on user
  request.

## Baseline

Reproduce the failure, prove the cause, then fix it.

In every step and in the final report, replace every secret with `<REDACTED>` in
shown commands, output, and artifacts. Keep credentials in the environment.

1. **Loop.** Before changing code or policy, name one command that drives the
   failing path and asserts the user's exact symptom: error text, wrong output,
   stale path, or drift signal. This command is the *loop*.
   - Prefer the closest existing validator, test, CLI invocation, fixture
     replay, or generated-artifact check.
   - If the loop is hard to build, slow, or flaky, apply
     [Technique depth](#technique-depth).
   - If you cannot build a loop, stop. List what you tried and ask for
     environment access, a redacted artifact, or permission for temporary
     instrumentation. Do not hypothesise without a loop.
   - Run the loop at least once. Show the redacted invocation and output.
   - Do not fix a nearby failure that differs from the user's symptom.
2. **Reliability.** Record the reproduction rate, for example as failed runs out
   of total runs. If the failure is flaky, raise the rate with controlled
   repetition or narrowed timing until it is debuggable, and record the
   repetition count.
3. **Hypotheses.** Rank three to five falsifiable hypotheses, each with the
   prediction it makes. Example: "If the cache is stale, the failure disappears
   after a cache reset."
4. **Probes.** Probe one variable at a time.
   - Tag temporary instrumentation with a unique `DEBUG-` marker. Remove every
     `DEBUG-` probe before you finish.
   - Common mistakes: broad logs or broad refactors instead of one-variable
     probes, and claiming a root cause when the evidence only proves correlation.
   - Do not fix before the evidence identifies the root cause.
   - One *round* is one ranked list from step 3 and its probes. If no hypothesis
     is confirmed, go back to step 3 with the new evidence. After two rounds,
     stop. Report what you tested, what you ruled out, and what is still open. Do
     not claim a cause or a fix.
   - If you stop after a fix that failed step 6, undo that fix and the regression
     check you added for it, and describe both in the report. A check that passes
     while the loop fails does not reproduce the bug. If they overlap with
     changes that are not yours, leave everything in place and ask.
   - If the user asked only for a diagnosis, stop when a cause is confirmed.
     Report the loop, the reproduction rate, the root cause, and its evidence.
5. **Regression before fix.** A *correct seam* lets a check reproduce the
   real failing path at the call site.
   - If a correct seam exists, use `/internal-tdd` for the red-green-refactor
     loop. Make the regression check fail on the bug, apply the root-cause fix,
     and watch the check pass. This step still applies without `/internal-tdd`.
   - If no correct seam exists, apply the root-cause fix, verify it with the
     loop, and record the seam gap as a finding.
6. **Close.** Rerun the original loop at the repetition count from step 2. Do
   not test only the guessed fix path. One green run does not prove a flaky fix.
   If the loop still fails, the hypothesis is not confirmed and its round is used
   up: apply step 4.

## Technique depth

- If the loop is hard to build, slow, or flaky, or if minimisation,
  instrumentation, or seam analysis needs more depth, load
  `/mattpocock-diagnosing-bugs`.
- If the core is unavailable or no longer describes a feedback-loop discipline,
  do not use it. Continue with the baseline and report the gap.

## Completion requirements

At every exit, including an early stop, confirm that every `DEBUG-` probe was
removed, and each throwaway fixture or debug-only file removed or listed with its
path and next step.

If you stopped at step 1 or 4, also give the report that step asks for.
Otherwise, meet every requirement before you close:

- Name the loop, the exact failure it reproduced, and the reproduction rate.
- State the root cause, the winning hypothesis, and the change that fixed it.
- Show the regression check failing before the fix and passing after it, or
  the explicit seam gap.
- Show the original loop passing at the recorded repetition count.

Optionally use `/superpowers-verification-before-completion` before claiming
the bug, original loop, or drift signal is fixed. The requirements above apply
without it.
