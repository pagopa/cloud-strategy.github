# Writing for All Models

Apply these rules to every section you write or rework. Write for the weakest
model that will run the skill, and check that a frontier model loses nothing.
An economy model follows what the text says. It does not reliably infer a
missing step, an implied default, or the meaning of a metaphor.

## Contents

- [Structure](#structure)
- [Rules and conditions](#rules-and-conditions)
- [Words, commands, and examples](#words-commands-and-examples)
- [Placement and removal](#placement-and-removal)
- [Size](#size)
- [Limits for frontier models](#limits-for-frontier-models)
- [Example](#example)

## Structure

- **Open with the contract.** Before the first procedure, state the result and the
  evidence to return, the data that the skill needs, when to use the skill, and when
  not to use it, with the owner of each exclusion. If needed data is missing, the
  skill stops and names it. An economy model commits to the first workflow it reads.
- **Write trigger-first descriptions** with one narrow activation condition per
  branch.
- **Open a workflow section with a one-line principle** the agent can repeat, such
  as "Freeze criteria before reading outputs." One line covers all its steps.
- **Number steps only when order matters.** Give each step one goal, at most one
  decision, and an end the agent can observe, such as command output, a file, or
  a filled field. Keep pure reference material in bullets or tables.
- **Write a branch as a branch.** Put "If there is no `<input>`, stop and ask"
  under the step where it can happen. Do not number it as a step of its own.

## Rules and conditions

- **Put each limit next to the action it limits.** State a prohibition,
  permission, or exception immediately before the step where it applies. A limit
  that applies everywhere goes before step 1.
- **Write conditions as `If <observable condition>, do <action>; otherwise
  <action>`.** Leave out "otherwise" when the other case needs no action. Open
  each conditional bullet with its condition or trigger word.
  Replace "as appropriate", "when needed", and "properly" with the condition.
- **Do not invent a default.** If the source names no fallback, list the missing
  default as a proposal for the owner.
- **Say which rule wins** when two rules can apply to the same action.
- **Say what happens on failure.** For each step that can fail, name the retry
  limit, the fallback, or "stop and report". An unrun check is never a pass.
- **Write one instruction per sentence in procedures.** Move nested exceptions to
  their own bullets.
- **Keep the reason** for a rule that is not self-evident, in one clause. A
  frontier model uses it to handle cases the text does not list.

## Words, commands, and examples

- **Use one term per concept** in `SKILL.md`, references, and eval cases. Define
  a coined term at first use. Keep required technical names. Prefer a literal
  condition to a metaphor. This overrides the leading-word advice in
  `mattpocock-writing-for-agents`.
- **Make bounds concrete.** Replace a vague bound with a threshold, template, or
  example from the source, such as "under 30 lines".
- **Name the proof, not the control.** Say which proof the work needs. Name no linter or
  other checking tool, no hook, and no CI job. A skill may name a tool that is the
  subject of its work, such as an infrastructure CLI.
- **Give the exact command** of a bundle script or of such a tool, its success
  signal, and the action on failure. Use an existing command first. Add a bundle
  script only for mechanical steps that the agent repeats or gets wrong, because
  each script needs its own upkeep. Say in which case to run it, and leave ambiguous
  evidence to a person.
- **Show one short example when the format matters.** Use `<placeholders>` for
  the parts that vary. Write examples that differ from every eval prompt in the
  bundle's pack: a copied prompt teaches the case and inflates the score.
- **Treat each example as real code.** It obeys the rules of the skill, and a check
  runs it when possible. Label an example that is only an illustration. If an example
  is wrong, correct its other copies in the files that the task may change, and report
  the others.

## Placement and removal

- **Keep in `SKILL.md`** every rule, permission, and stop condition that applies
  to all runs. A stop condition of one branch may live in the reference that the
  branch must read before it starts.
- **Move to a reference** only detail that one branch needs. The step that needs
  it must say "If `<condition>`, read `<file>` before `<action>`". A list of
  links at the end of the file is not enough.
- **Prove a removal** when `SKILL.md` asks for a run or a control:
  - *Economy run:* remove one instruction and change nothing else. Run the same tasks,
    data, and criteria with and without it, more than once, and include a case that
    needs that line. Compare only tasks with similar risk and size, in the same period.
    Your own behavior is not evidence: a frontier author infers the line it is about to
    delete. If the result is uncertain, keep the line and look for the cause. If no
    reliable comparison exists, name the data to collect.
  - *Verified control:* the only proof for the last statement of an essential limit. It
    refuses one bad case, accepts one valid case, and runs in each
    repository that uses the language. Until then, keep the limit. If it covers only the
    measurable part of a rule, move only that part and keep the rest.
- **Merge two rules** only when they share a trigger and an authorization
  regime. An unconditional ban, a per-turn request, and an exact-path
  authorization are three regimes. Before a merge, map the cases that cover
  each rule and run or review them after the merge.

## Size

- Keep the `SKILL.md` body within 220 non-empty lines. The host validator reports
  a longer one.
- Keep the description within 1,024 characters. Copilot refuses to load a longer
  one, and the frontmatter checker blocks it.
- Keep dates, counts, and run IDs out of the description. They change text that
  every session loads.
- Keep references one level deep. Add a list of contents to a reference over 100
  lines.

## Limits for frontier models

- Do not split work into steps that force one tool call each.
- For judgment work, give decision criteria instead of a fixed answer.
- Do not repeat a rule for emphasis. State it once, where it applies. If you
  move a rule into `SKILL.md`, remove it from the reference.

## Example

Before:

> Handle large exports carefully, validating as appropriate and escalating when
> needed.

After, when the source contract sets the 50 MB limit and the check command:

> 1. Read the export size. If it is over 50 MB, stop and ask for approval;
>    otherwise continue.
> 2. Run `<check-command> <file>`. Success is exit code 0. If it fails, report
>    the first error and do not publish the export.

If the source contract sets no limit, keep the sentence and propose one.
