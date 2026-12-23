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

- **Approval:** ask before the first model call. State the models, the number of
  runs, the judge, and any external service that will receive the content. The
  approval covers only that plan.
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
- `<run-dir>`: a new absolute folder for each round, such as
  `/tmp/skill-eval-<name>-round1`. Keep it outside the repository, so that a
  tested model cannot find the expected answers.

### 1. Check the inputs

Collect the candidate folder, the baseline folder (or `none` for a new skill),
and the case IDs. If the skill has no eval pack, stop and route to
`/internal-skill-creator`. If the user names no cases, propose two cases with
critical assertions, one of them with `held_out: true`. If no held-out case is
tested, say so in the report.

Read [`references/running-cases.md`](references/running-cases.md), list the models
of each installed host, and choose the two models with the table in
[Roles](#roles). Choose a usable host for each one.

**Complete when:** each folder contains a `SKILL.md`, every case ID exists in the
pack, and each role has one listed model with a usable host.

### 2. Get approval

Compute the runs: `cases x 2 models x 2 versions x repeats`. Use one repeat unless
the user asks for more. The judge adds one call per case. Plan one round, or up
to three when `/internal-skill-creator` will correct failures between rounds. A
later round needs no new approval only if the cases, models, and judge are the
same. Send the plan and wait for the answer:

```text
Skill: <name>. Cases: <ids>. Rounds: <1 to 3>.
Runs per round: <number>, plus <cases> judge calls and one retry for a blocked run.
frontier: <model> via <host>. economy: <model> via <host>. judge: <model> via <host>.
First choice not listed: <role and reason, or none>.
External services that receive the skill text: <names or none>.
```

**Complete when:** the user approved this exact plan.

### 3. Prepare

Repeat `--case` and `--model` for each value:

```bash
python3 <this-bundle>/scripts/skill_eval.py prepare --run-dir <run-dir> \
  --candidate <new-folder> --baseline <old-folder-or-none> --case <case-id> \
  --model frontier=<host>:<model> --model economy=<host>:<model>
```

**Complete when:** the command exits 0 and prints the number of cells you
announced.

### 4. Run

If your host runs commands in a sandbox, first request permission to run this
command outside it. The command needs the network and starts another CLI.

```bash
python3 <this-bundle>/scripts/skill_eval.py run --run-dir <run-dir>
```

For each `manual` cell, follow the manual host steps in the reference. If a cell
is `blocked`, read its reason. Run the command once more only for a timeout or a
temporary service error; it skips the cells that already have an answer.

**Complete when:** every cell has a `response.md` or a recorded reason.

### 5. Grade

1. Read [`references/grading.md`](references/grading.md).
2. Write the sheets:

   ```bash
   python3 <this-bundle>/scripts/skill_eval.py sheets --run-dir <run-dir>
   ```

3. Give each `grading/<case-id>.md` to the judge in a separate session. If no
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
