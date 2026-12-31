---
name: internal-gateway-execute-plans
description: Use when the user invokes execution of an identified retained implementation plan or resumes its authorized tasks.
---

# Internal Gateway Execute Plans

Execute one identified retained plan continuously through `/mattpocock-implement`.
The user's invocation authorizes its declared tasks. This gateway owns scope,
progress, checks, and one final execution review.

## When to use

- The user asks to execute a plan identified by explicit path or unambiguous
  active conversation context.
- The user resumes that plan or its explicitly selected subset, preserving the
  current source and stable task contracts.

## When not to use

- Unclear idea: execute nothing. Ask one specific question with your
  recommendation. For a longer interview, the user can call `grill-me`; do not
  start it.
- Missing plan: route to `/internal-gateway-writing-plans`.
- Legacy `## Execution Manifest` plan or historical run file: keep it read-only.
  It grants no current authority and does not block a normal resume of a current
  plan. Route explicit re-authoring to `/internal-gateway-writing-plans`.

## Rules for every run

- **Write perimeter:** each task's declared writable paths are its perimeter.
  `Files likely touched` is not authority.
- **Progress exception:** in the selected plan's `Progress` section, update only
  checklist state and concise execution or blocker evidence, including the
  starting state from step 3. Do not change requirements or scope there.
- **Scratch:** apart from the retained plan in `tmp/.plans/`, use `tmp/` only for
  disposable scratch. It does not authorize plan targets outside the declared
  writable paths.
- **User work and Git:** preserve user changes. Never stash, overwrite user work,
  stage, commit, create a branch, or create a worktree.
- **Separate authority:** new targets outside the approved plan and separate
  provider or destructive actions need their own authority.
- **Stop** on conflicts, unsafe or out-of-scope work, and material contract
  changes.
- **Direct evidence:** when correctness depends on file content, read the file, not
  a subagent's summary. You, the parent, must verify every factual claim a
  subagent returns, including file content, counts, and pass/fail, before
  recording it as evidence.
- **Counts:** take derived counts, including file and test-case totals, from
  commands run in this session, and record each command. Never write them from
  memory.

## Workflow

### 1. Select the plan and confirm authority

- Select the explicit path or active plan. Ask which plan only when selection is
  ambiguous. Never choose the latest file merely by timestamp.
- An explicit natural-language execution request is sufficient when the plan is
  unambiguous, without a skill mention.
- A vague acknowledgement, such as "looks good", is not an execution request. A
  writer result, readiness flag, or internal skill call is not a user invocation.
- The user's invocation approves every declared task unless the user limited the
  subset. Do not ask for another plan approval or a confirmation after each task.

**Complete when:** one plan and its authorized tasks are identified.

### 2. Check the task contract

- Verify that the source is coherent. Use the plan's stable task IDs, criteria,
  dependencies, checks, writable paths, and explicitly selected human gates.
- If a required reference is unresolved, block the affected tasks.
- If the source or a contract changed materially, require reevaluation and
  reapproval, not reconstruction from the spec.
- Checkbox and concise verification or blocker changes in `Progress` are state,
  not contract drift, and do not invalidate approval.

**Complete when:** each authorized task is ready or has a named blocker.

### 3. Record the starting state before any write

1. Record in `Progress` HEAD and the authorized files that are already changed or
   untracked. Do this first, before you create the copy.
2. Copy only the files with existing user edits to `tmp/`, and add the path of the
   copy to `Progress`.

- On resume, use the recorded state and copy. Do not replace them with the current
  state. Delete the copy when the plan is `CONCLUSO`.
- Do not copy secrets or follow symlinks outside write authority.

### 4. Hand off to the implementer

Pass the identified plan and the full authorized task set to
`/mattpocock-implement`. Do not replace it with a parallel executor or widen
scope. Keep the `/internal-tdd` posture and native checks authoritative.

- If it is not loaded, locate and read its `SKILL.md` in the declared skill roots
  without asking for another mention.
- A readable file does not prove execution capability. If the file is missing or
  the host cannot run it, report that before affected writes. Do not substitute
  another executor.

Its commit and review instructions are subordinate to this gateway:

| `/mattpocock-implement` asks for | Do this |
| --- | --- |
| A commit | No Git mutation |
| A review per invocation | No routine full review per task; one whole-plan review in step 6 |

### 5. Execute the tasks

- Execute in dependency order. Run each task's required checks and record their
  actual results in `Progress`. Count a task as complete only after they pass.
- Continue through automatic checkpoints and repair safe in-scope failures without
  routine permission prompts. Stop at each human gate the user selected.
- A blocker stops the affected tasks and their dependents. Independent authorized
  tasks may continue.
- If you discover a scope-changing decision, record the pending decision or
  blocker in `Progress` before the next task starts. If writable paths, acceptance
  criteria, dependencies, or checks change, stop the affected tasks until
  reapproval.
- A failed or unavailable required check blocks whole-plan completion.
- Do not add skill evaluation runs or baselines to an approved plan. Report
  optional unavailable evaluations as `not-run`. Structural validation does not
  prove skill behavior.
- Paid runs require an explicit initial spending limit.

**Complete when:** every authorized task passed its checks. If a blocker remains,
do not start step 6. Report the state and say that the completed work is not yet
reviewed.

### 6. Review the whole plan once

Give `/internal-review-code` one final review package: the plan requirements and
the actual changes from execution start to end, including untracked files,
deletions, and both rename endpoints.

- Override the reviewer's commit-range defaults with this package.
- Use HEAD and the initial state from step 3 to separate user edits from execution
  changes. Inspect untracked files without staging.
- Report missing attribution evidence honestly.
- Repair in-scope findings and rerun the affected checks. After each repair round,
  recheck only the corrected points; do not repeat the full review.
- After two repair rounds, stop and report the remaining findings.
- If the review returns `REVIEW BLOCKED`, stop and report the missing evidence.

## Chat status

At meaningful changes, show an emoji, the plan name, verified completed/total
tasks, the current task, and a short localized state. For example:

`🔄 <plan name>: <verified>/<total> task, <current task>, IN CORSO`

In Italian use `IN CORSO`, `IN VERIFICA`, `NON CONCLUSO`, `BLOCCATO`, or
`CONCLUSO`.

- While final checks or review are pending, use `IN VERIFICA`.
- Use `BLOCCATO` when the plan needs a user decision or an external resource.
- Use `NON CONCLUSO` when work remains but needs nothing from the user, such as
  after an interruption or two repair rounds.
- When blocked or unfinished, name the reason, remaining work, and next action.
- Use `CONCLUSO` only after all required tasks, checks, and the final review
  finish.
- Keep material warnings and evidence gaps visible without a separate status
  store.
