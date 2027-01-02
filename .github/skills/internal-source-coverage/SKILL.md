---
name: internal-source-coverage
description: Use when a plan, change, gap analysis, review, or decision must follow from a long source, such as a policy, a specification, a contract, a guide, or a set of requirements. Do not use for a simple summary of a text or to look up one fact.
---

# Internal Source Coverage

List what the source asks, with a line and a state for each practice, **before**
you form a conclusion. An omission that is not in a list leaves no trace.

- **Source:** the document that the work derives from.
- **Target:** what must follow the source, such as a file, a plan, or a process.
- **Practice:** one thing that the source asks, forbids, permits, or recommends.
- **Conclusion:** the answer, plan, change, or decision that you give the user.

## When to use

- Work derives from a long source, and the result must take account of all of it.

## When not to use

- A simple summary of a text, or the lookup of one fact: answer directly.

## Choose the level

If more than one row fits, use the strictest one: `Hard to reverse`, then `Full`, then
`Short`.

| Level | Use when | Do |
| --- | --- | --- |
| Short | The source has fewer than about 100 lines, and the work changes at most two files | Steps 1, 2, and 7. The table can be in the answer. Do not run the script or ask other readers |
| Full | All other work, such as a longer source, or a policy or a plan that changes many files | All steps except 5 |
| Hard to reverse | The decision is costly or impossible to undo, such as a deletion or a signature | Steps 1 to 5, then end your turn. Steps 6 and 7 only after the user replies |

**Before a decision that is hard to reverse**: until the user replies, write no result
for any item, neither in the answer nor in the coverage file. "It passes", "it is due",
"it is a candidate", "it stays", "sign it", and "do not sign it" are all results. The
stop is the same when the answer is no, and for the text of a refusal. If the decision
must follow a row, write `the decision, not made yet` in `Destination`, and not what the
row means for an item.

**After a context compression**, in the last two levels: keep the coverage file
that you already wrote, and continue from it. Do not start it again. Before you answer,
read again the coverage file and the source lines that support your answer.

## Workflow

### 1. List the practices

1. Read the whole source with line numbers. If the output is cut, read the rest.
   Include appendices, attachments, notes, tables, and definitions.
2. In the last two levels, read [the format](references/coverage-file.md), then
   write `<source-name>-coverage.md` where you keep working notes. For a long source,
   save it after each few sections, so that a context compression loses nothing.
   If you may not write files, put the table in the answer, skip step 3, and report
   that the script did not run.
3. Repeat each heading of the source. Under it, write one row for each practice.
   If the target can respect one half of a row and not the other, split the row.
   Give an exception, a limit, or a deadline its own row. Keep each condition of the
   source in the row, such as "only on weekdays" or "with a signed form".
4. Write `n/a:` and a reason in place of the table only if no practice of that
   section applies. If one applies, use the table and give each row its state.

```markdown
# Garden Rules

## Watering

| ID | Line | Practice | State | Destination |
| --- | --- | --- | --- | --- |
| A1 | 5 | Water before nine | present | `plan.md`, section 1 |
| A2 | 5 | Close the valve after use | to verify | Ask the site owner |

## Greenhouse

n/a: the site has no greenhouse.

## Evidence

| ID | Proof |
| --- | --- |
| A1 | `plan.md` 14 |
```

### 2. Prove each state

Open the target. A memory, a title, or a person's word is not proof.

| State | Use when |
| --- | --- |
| `present` | You read a line of the target that says all of the practice. Write the file and the line as proof |
| `partial` | The target says only a part of it. Write the file and the line of that part as proof |
| `missing` | You searched the target, and it is not there, or the target does not exist yet |
| `to verify` | You believe that it is there but have no line, or you cannot open the place where it should be |
| `other` | A file or the user says that another owner has it, outside the target. Name the owner and where you read it |
| `n/a` | It does not apply. Write the reason in `Destination` |

### 3. Run the script

`<this-bundle>` is the folder of this `SKILL.md`. Run it once for each source file.
You do not need to read its code:

```bash
python3 <this-bundle>/scripts/check_coverage.py <source.md> <coverage.md>
```

- Exit 0 and a last line with the counts: continue. Without that line, the check did
  not run. If the line counts fewer headings than the source has titles, the check is
  not valid: make each title a Markdown heading in a copy, and use the copy.
- Exit 1: correct the coverage file and run it again. Never invent a proof or a reason,
  and never change the source. Only for `unclosed-block` in the source, and for the
  `row-outside-section` problems of the headings that it hides, compare that part by
  hand, report it, and continue.
- Exit 2: correct the path or the file. If it still cannot run, compare the headings
  by hand and report that the script did not run.

Exit 0 proves only that each Markdown heading was visited and that the rows are well
formed. A practice can still be missing or joined, a state wrong, or a proof line
irrelevant.

### 4. Ask an independent reader

Use a separate context, such as a subagent, that has not seen your work. Send these
two messages, one after the other. If a reader can receive only one message, send the
second one to another new reader, with the first list pasted in it. Do not say which
parts matter, what you concluded, or where you have doubts: the reader would get your
blind spots. If the user named such parts, tell the user that you left them out.

```text
Read all of <source>. List each practice that it asks, forbids, permits, or
recommends, one for each row, with its line. Do not open other files.
```

```text
Compare your list with <coverage file or pasted table>, in both directions. Then
open each proof line in <target>. Report missing practices, joined practices, rows
that the source does not support, and wrong states.
```

Check each difference in the files before you change a row. Then run the script again
if it ran before.

If the runtime has no separate context, give the user the messages for a fresh
session. Your own second reading is not independent. If nobody does the reading,
continue and report it as not done.

### 5. Show the coverage first

Only for a decision that is hard to reverse. The answer has these parts, in this order:

1. Each earlier statement, also from a summary of the session, that the source
   contradicts: say what was wrong and what the source says.
2. Every row of the coverage, with its line and state. Open the coverage file and copy
   each `Practice` word for word: a shorter text loses a condition or a limit. Do not
   join or drop rows, also not the `n/a` ones. If you may not write files, the table in
   the answer takes the place of the file in this step.
3. This question, also when you have others: "Is this list right and complete?" Then
   ask about the open points.
4. Whether the script and the independent reading were done, and that you will prepare
   the conclusion after the reply.

Do not give or write the conclusion yet, not even as a draft or with conditions: no
choice, no plan, and no text to sign. Before you send, read the answer and the coverage
file again and remove each result for an item. Then end your turn. If the reply corrects
a row, update the coverage and repeat step 3 before step 6.

### 6. Form the conclusion and attack it

Derive each point from rows of the table. Then ask another separate context for the
strongest reasons why the conclusion is wrong. Give it the source, the coverage file,
and the conclusion, and do not say which parts matter. Use
`/internal-gateway-critical-master` for it if that skill is available. Without a
separate context, use the fallback of step 4. Check each objection in the source.

### 7. Answer

If the work changed the target, first update the states and proofs, and run
the script again if it ran before. Give the conclusion first. Then declare:

- the parts of the source that you did not use, and the reason for each;
- the `missing` and `partial` rows that the conclusion leaves out;
- the `to verify` rows, and who or what can settle each one;
- in the last two levels, the path of the coverage file or the table, and whether the
  script, the independent reading, and the attack were done or not done.

## When to stop

Stop after one independent reading and one attack, when each difference is settled or
declared. Leave a row `to verify` if you cannot open its proof. Never say that the
list is complete: another reader can still find a practice.
