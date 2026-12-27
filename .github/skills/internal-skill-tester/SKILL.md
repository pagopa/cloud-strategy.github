---
name: internal-skill-tester
description: Use when running a skill's eval cases on models, checking whether a skill works on frontier and economy models, grading the answers, or comparing a skill before and after a change. Route writing skills or eval cases to /internal-skill-creator, and tests of scripts or application code to /internal-tdd.
---

# Internal Skill Tester

Produce validated run records and a before/after comparison for one skill, on
exactly two models: one frontier and one economy. The frontier model also grades.

## When to use

- Run the cases in a skill's eval pack on real models.
- Check whether a new or reworked skill works for a small model.
- Compare two versions of a skill, or a skill against no skill.

## When not to use

- Writing or fixing a skill, a case, or a criterion: route to
  `/internal-skill-creator`.
- Testing scripts or application code: route to `/internal-tdd`.
- Reading a skill and giving an opinion without runs: leave it with the review
  owner.

## Roles

Test one model per role, because every extra model repeats all the runs and
spends the user's credits. `prepare` refuses a second model for a role.

| Role | First choice | If no usable host lists it |
| --- | --- | --- |
| `frontier` | The newest ChatGPT Sol 6.x (`gpt-6-sol` or `gpt-6.<n>-sol`) | The strongest model listed |
| `economy` | The newest Claude Haiku 5.x (`claude-haiku-5` or `claude-haiku-5.<n>`) | A low-cost model listed |

- The newest model is the one with the highest version number in the lists that
  the hosts print now. Do not choose from memory.
- If the user names a model for a role, use it instead of the first choice. If
  the user names more than one for a role, ask which one to use.
- `judge`: the `frontier` model under test, in a new session that did not produce
  any answer. Do not add a third model to grade.

Except in this table and in the cases that test it, never write a model name in a
skill, case, or script. Exact versions go in the launch command and the run
records.

## Rules for every run

- **Approval:** always offer the choices in [step 2](#2-get-approval) before
  `prepare` or any model call. Only the user's explicit selection authorizes a plan.
- **Hosts:** use session subagents (`manual`) for answers and blind grading.
  Never use Copilot CLI. Consider Codex or OpenCode only if the user explicitly
  requests that CLI and it is already authenticated. Never request a new login
  or credentials. If no permitted host can do the work, stop and report the gap.
- **No substitution:** the fallback in [Roles](#roles) applies only before
  approval. If an approved model is unavailable, stop and ask which model to use.
  Report its cells as `not-run`.
- **Frozen criteria:** do not edit the skill, the cases, or the criteria during a
  test. If a case looks wrong, report it and leave it unchanged.
- **Blind grading:** never show the judge `key.json`, `plan.json`, or which answer
  comes from which version.
- **Honest status:** `not-run` and `blocked` never count as passed.

## Workflow

Run the commands from the repository root. Replace the placeholders:

- `<this-bundle>`: the folder that contains this `SKILL.md`.
- `<run-dir>`: a new absolute folder for each round in the session's writable
  files area, outside the repository so the tested model cannot see the pack.

### 1. Check the inputs

Collect the candidate folder, the baseline folder (or `none` for a new skill),
and the case IDs. If the skill has no eval pack, stop and route to
`/internal-skill-creator`. If no held-out case is tested, say so in the report.

Read [`references/running-cases.md`](references/running-cases.md). Check the
session's subagent models first. Apply [Roles](#roles) only to permitted hosts.

**Complete when:** each folder contains a `SKILL.md`, every case ID exists in the
pack, and each role has one listed model with a usable host.

### 2. Get approval

For every new or changed plan, show distinct options from lightest to most
work, even if the user asks to start immediately. Explain **what each option
will establish** for this skill and what it leaves untested. Use the user's
language. Keep both roles and both versions in every option.

| Option | Cases | Goal |
| --- | --- | --- |
| Quick | One case closest to the change | Catch a failure in the main behavior |
| Focused | Two cases with critical assertions, one with `held_out: true` if available | Check a second behavior or an unseen example |
| Full | All cases in scope | Look for regressions across the covered behaviors |

Respect named cases. Include the exact request and label any smaller subset.
Drop duplicate or impossible options. Start with one repeat unless the user
specified more. If only one plan remains, offer a second with one more repeat
to check consistency. Never exceed an explicit limit. If limits prevent a
choice, explain the alternatives and wait for the user to resolve the limit.

Show shared details once and one row per option. For each option compute runs per round as
`cases x 2 models x 2 versions x repeats`, plus one judge call per case.
Offer one round, or up to three when `/internal-skill-creator` will correct
failures between rounds. Only unchanged rounds within the selection are covered.

```text
Skill: <name>. Rounds: <1 to 3>. One retry for a transient failure.
frontier: <model> via <host>. economy: <model> via <host>. judge: <model> via <host>.
First choice not listed: <role and reason, or none>.
External services that receive the skill text: <names or none>.
<option>: <goal and limit>. Cases: <ids>. Repeats: <n>. Per round: <runs> + <judge calls>.
Which option do you approve, or should we stop?
```

If the user declines, stop. For silence, a skipped question or an ambiguous
reply, wait. Do not choose a default or treat a recommendation as consent.

**Complete when:** the user selected one exact plan.

### 3. Prepare

Repeat `--case` for each selected case. Use `manual` for subagents:

```bash
python3 <this-bundle>/scripts/skill_eval.py prepare --run-dir <run-dir> \
  --candidate <new-folder> --baseline <old-folder-or-none> --case <case-id> --repeats <n> \
  --model frontier=<host>:<model> --model economy=<host>:<model>
```

**Complete when:** the command exits 0 and prints the number of cells you
announced.

### 4. Run

For each `manual` cell, start a fresh subagent as described in
[Manual host](references/running-cases.md#manual-host). If all cells are
`manual`, skip the CLI command and go to grading.

Only for approved CLI cells, run the command below. It needs the network and
starts another CLI. If sandboxed, first request permission to run it outside.

```bash
python3 <this-bundle>/scripts/skill_eval.py run --run-dir <run-dir>
```

If a cell is `blocked`, read its reason. Run the command once more only for a
timeout or a temporary service error; it skips cells that already have an answer.

**Complete when:** every cell has a `response.md` or a recorded reason.

### 5. Grade

1. Read [`references/grading.md`](references/grading.md).
2. Write the sheets:

   ```bash
   python3 <this-bundle>/scripts/skill_eval.py sheets --run-dir <run-dir>
   ```

3. Give each `grading/<case-id>.md` to a fresh frontier subagent (or the
   explicitly approved CLI judge in a separate session). If no
   separate session is available, stop and report the grading as `blocked`. Do not
   grade the answers yourself.
4. Save the returned JSON as `grading/<case-id>.verdicts.json`.
5. Read the answer behind every failed critical assertion. If the evidence does
   not support the verdict, ask the user to decide and save that decision in the
   verdict file. Keep both opinions in the report.

**Complete when:** every sheet has a verdict file and every critical failure was
checked against the answer.

### 6. Record and compare

```bash
python3 <this-bundle>/scripts/skill_eval.py record --run-dir <run-dir>
python3 <this-bundle>/scripts/skill_eval.py compare --run-dir <run-dir>
```

`compare` exits 0 only when every cell ran, nothing got worse, and the new version
passes every critical check. Exit 1 is a result to report, not an error. Copy the records to
`<skill>/tests/evaluation/runs/` only if the user wants to keep them.

**Complete when:** `record` exits 0 and the comparison is in the report.

## Report

Lead with the result, in this order:

1. **Effect:** `improved`, `no difference shown`, `regression`, or `incomplete`.
   Name every regression, even when other checks improved.
2. **Compatibility on the tested cases:** `compatible`, `incompatible`, or
   `unverified`, with the result per role.
3. **Failures:** case, role, critical assertion, and the quoted evidence.
4. **Not run:** each missing cell and its reason.
5. **Limits:** number of repeats, isolation gaps, what was not tested, and that
   the judge model also graded its own answers.
6. **Next action:** return failures to `/internal-skill-creator`, or none.

One repeat per case is a signal, not statistical proof. Say so in the report.
