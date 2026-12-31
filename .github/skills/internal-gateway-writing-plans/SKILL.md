---
name: internal-gateway-writing-plans
description: Use when the user explicitly requests one retained implementation plan from an approved design, reviewed spec, concrete requirements, or a legacy plan to re-author. Route one-session work to /internal-gateway-simple-task.
---

# Internal Gateway Writing Plans

Write one practical plan through `/addyosmani-planning-and-task-breakdown`.
The planner owns task breakdown and quality. This gateway owns the output,
scope, checks, and boundary between planning and execution.

## When to use

- The user explicitly requests a plan from an approved design, reviewed spec,
  concrete direct requirements, or a legacy plan for re-authoring.

## When not to use

- Unclear idea: write no plan. Ask one specific question with your recommendation.
  For a longer interview, the user can call `grill-me`; do not start it.
- One-session implementation: route to `/internal-gateway-simple-task`.
- Execution: when the user asks to execute the identified plan, route to
  `/internal-gateway-execute-plans` without another confirmation.

## Rules for every run

- **Planning only:** do not implement or execute the plan, mutate Git, or create
  runtime state. Producing a plan or internally calling a skill grants no
  execution authority.
- **Existing work:** preserve user work and protected bundles.
- **Missing evidence:** name missing sources or dependencies without inventing
  paths or claiming readiness.

## Workflow

### 1. Check eligibility

Require a plan request, readable source, target, and anti-scope.

- An approved design, reviewed spec, or concrete requirements with no open decision
  need no new discovery round. Approval of the source grants no implementation
  authority.
- Compare the source with accepted requirements, using its version when
  available. Resolve missing content or material differences. State where the
  user's latest explicit requirements supersede the source.
- A legacy `## Execution Manifest` plan is read-only conversion input. Write a new
  plan only on explicit re-authoring, and inherit no legacy authority.
- If the request suggests a solution, state the need apart from it in the plan. Do
  not replace the suggested solution without the user's decision.
- If people could read a term in two ways, take its meaning from the source. If the
  source does not settle it, ask the user. State that one meaning in the plan and
  use the term only with it.
- If the work is high-risk and nothing shows that the source had a critical review,
  offer one by `/internal-gateway-critical-master` before you write the plan. An
  approval is not a critical review. High-risk work is hard to reverse, crosses teams
  or systems, has a high blast radius, or carries governance or regulatory risk. Do
  not offer the review for other work.
  - The review is optional. If the user declines, write the plan without it. Do not
    offer it again for the same source.
  - If the review runs, the user decides each open finding (🛑, 🚧, 💹) before you
    write the plan: integrate, reject, accept the risk, or route it to another
    owner. Integrate no finding on your own.

**Complete when:** all four inputs are present, each ambiguous term has one meaning,
the user has answered any review offer, and no material difference or review finding
is open.

### 2. Set the output path

The request authorizes one plan at `tmp/.plans/YYYY-MM-DD-HHMM-<topic>.md`, using
creation time and a dash-case topic.

- Keep requested alternative filenames under `tmp/.plans/`.
- Preserve existing plans: use a distinct suffix on collision. Update a plan in
  place only on explicit replanning. Do not migrate plans.
- Create tracker items or another task list only on explicit request.

### 3. Check operations against the executor

Read the `SKILL.md` of `internal-gateway-execute-plans` as a contract. Do not run
it.

- Check local files, dependencies, validation commands, and whether each required
  operation is allowed and available under that contract. Command existence alone
  does not establish operation compatibility.
- If a required operation is unsupported, name it and ask the user to remove it or
  approve a supported alternative. Withhold an executable plan until the user
  resolves the conflict. Changing the executor contract requires separate
  authority.
- If an explicit mandatory check has no usable path, name the missing capability
  and resolve that requirement before promising the check. Do not invent a runner,
  silently waive the check, or equate structural validation with behavior.
- A supported setup step may be a prerequisite task with its own scope and check.
- Skill evaluations, including writer-to-executor trials, are optional unless the
  user explicitly requires them. Do not require a runtime, judge, pilot, or
  evaluation baseline merely to write a plan. For skill edits, use available structural
  checks and review. Label unperformed behavioral evaluation `not-run`.

**Complete when:** no operation or mandatory-check conflict is open.

### 4. Hand off to the planner

Pass to `/addyosmani-planning-and-task-breakdown` the need, accepted requirements,
settled terms, relevant local evidence, target, anti-scope, exact output path, and
the executor's applicable workspace, operation, authority, and verification
constraints.

Override its defaults:

- **Output:** one Markdown file with overview, risks, detailed tasks, and
  `Progress`, not separate plan and todo files.
- **Git:** use the current branch and HEAD for comparisons. Require no branch,
  worktree, staging, commit, or stash.
- **Checkpoints:** automatic, unless the user selected a human gate.

Each task declares ID, acceptance criteria, dependencies, exact writable paths,
and concrete verification. For example:

```markdown
### T1: <title>
- Acceptance criteria: <observable result>
- Dependencies: <task IDs or none>
- Writable paths: <exact paths>
- Verification: <concrete check>
```

- `Files likely touched` is not authority. Protected paths require explicit
  authorization.
- Apply `/internal-tdd` when a task changes executable or evaluable behavior.
- For every count written into the plan, state the command that reproduces it or
  omit the count.
- Include task checks and one final review of execution changes, including
  uncommitted work.
- Keep checkboxes and concise check or blocker evidence in `Progress`, keyed by
  task ID. The executor also records its starting state there. Only progress may
  change without changing approval. It must not hide
  new criteria, dependencies, checks, or writable scope.
- If execution discovers a scope-changing decision, the executor records the
  pending decision or blocker in `Progress` before the next task starts. Any
  change to writable paths, acceptance criteria, dependencies, or checks blocks
  affected tasks until reapproval.

### 5. Review and return

Review coverage, scope, dependencies, and checks. If the breakdown added a
required operation, apply step 3 to it. Do not prove advance success: a plan
describes intended work and does not guarantee successful execution. Keep all
task contracts and progress in that one file.

Return the plan path, task IDs, and material limitations.
