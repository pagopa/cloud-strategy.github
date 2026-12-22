# Rework an Existing Skill

Use this branch when a skill must become clearer or work on more models while
its contract stays the same. Rework one skill per run.

Two terms are used below:

- **Baseline:** the frozen copy of the skill before any edit.
- **Ledger:** a table with one row for each obligation in the baseline.

## Allowed now, or a proposal

| Edit | Decision |
| --- | --- |
| Reorder, split sentences, unify terms, add an example of existing behavior | Apply |
| Rewrite a condition as if/then with the outcome the source already gives | Apply |
| Add a result line, a section principle, or a definition that only restates the source | Apply |
| Remove a line that repeats another line | Apply and name the line that stays |
| Move a rule earlier, or from a reference into `SKILL.md`, with the same condition | Apply and list in the report |
| New default, limit, or failure action | Proposal |
| Stronger, weaker, wider, or narrower rule or permission | Proposal |
| Changed trigger, description, route, or required output | Proposal |
| Merge or split of rules or skills | Proposal |
| Two source rules contradict each other | Keep both, report the conflict, and ask |

Do not apply a proposal until the user approves it. If you cannot reach the
user, keep the source text and list the proposal in the report.

## Steps

1. **Freeze.** Run `git status --short -- <target>`. If it lists edits that are
   not yours, stop and ask. If the target is ignored by Git, ask who else edits
   it. The baseline copy from `SKILL.md` step 1 goes to
   `tmp/.skill-rework/<name>/baseline/<name>`.
2. **Build the ledger** in `tmp/.skill-rework/<name>/ledger.md` before drafting.
   Read every Markdown file and `agents/openai.yaml` in the bundle. Add one row
   per rule: a trigger, exclusion, route, permission, prohibition, step,
   threshold, exception, or required output. Keep one sentence or bullet in one
   row, and quote only enough words to find it. For a file you will not edit, add
   one row that says `unchanged`. The script in step 6 already tracks commands,
   numbers, and links.

   ```markdown
   | ID | Kind | Baseline quote | Source | Condition | New location | Case |
   | --- | --- | --- | --- | --- | --- | --- |
   | L-01 | <rule, permission, stop, or output> | "<first words>" | SKILL.md:<line> | <always or if ...> | <fill in step 6> | <case ID or none> |
   ```

3. **Diagnose** in the same ledger file. For each passage an economy model may
   misread, write the quote, the likely wrong action, and the broken rule from
   [`writing-for-all-models.md`](writing-for-all-models.md). Mark it
   `observed` only when a run showed it; otherwise mark it `hypothesis`.
4. **Close coverage gaps.** For each `permission`, `stop`, or `output` row without
   a case, add a case to the eval pack. A prohibition is a `permission` row. Keep
   existing cases and criteria unchanged. List the other uncovered rows as gaps.
5. **Rewrite.** Apply only the edits marked "Apply" above. Keep the frontmatter
   and `agents/openai.yaml` byte-identical. If the frontmatter checker rejects
   the old quoting, fix only the quoting and pass `--accept frontmatter`.
   Keep `SKILL.md` within 120% of the baseline word count. The script counts
   every space-separated item, including list markers and frontmatter. If space
   runs out, spend it first on permission, stop, and output rules. If a heading
   changed, update the `source` anchors in the eval pack.
6. **Prove that nothing was lost.** Do all four checks:
   - Fill `New location` for every ledger row. The new text must keep the same
     strength, the same condition, and the same or an earlier reading point.
   - Trace every rule in the new text back to a ledger row. Remove a rule that
     has no row, or move it to the proposals. A result line, principle, or
     definition needs no row when it adds no obligation.
   - Run the script. Success is exit code 0. Restore each missing value, or pass
     `--accept "<value>"` and explain it in the report. Read every notice.

     ```bash
     python3 <this-bundle>/scripts/check_rework.py \
       --baseline tmp/.skill-rework/<name>/baseline/<name> --candidate <target>
     ```

   - Ask a separate session to compare both versions and list lost, added, or
     changed rules. Do not show it the ledger or your reasons. If no separate
     session is available, record that gap.

Then run the pack checker in step 4 of `SKILL.md`. Step 5 there hands the baseline folder,
the target folder, and the case IDs to `/internal-skill-tester`.

If the tester reports a failed critical check, return to step 3 of this file
with that case as evidence. Fix the general rule, not the case wording. Correct
at most twice. After two corrections, stop and report the remaining failures.

`SKILL.md` may exceed 120% only when a failed case needs the text. Pass that
case with `--growth-case <case-id>`.

**Complete when:** every ledger row has a new location, the script exits 0, the
second reader found no unexplained change or its absence is a recorded gap, and
proposals are listed separately.
