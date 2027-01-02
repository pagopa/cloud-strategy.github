# Authoring and Proportional Evaluation

## Is a skill needed

Take the answers from the request and the repository first. Ask only for the rest.

1. Rebuild the last real case from its request, change, checks, and review. If there is
   no case, ask for one and for the goal of the person. If the request is clear, ask this
   together with the text, not before it.
2. Say where the case needed help, and why. Look at all five capabilities, not only
   at the one that looks wrong: analysis (the problem is clear), preparation (data and
   command are ready), reliability (a proof exists), collaboration (a colleague can
   check it), and improvement (the next task reuses it). For each one, say what exists,
   which evidence proves it, and what is missing.
3. Stop at the first of these that is enough: the documentation alone, one reliable
   command, or a control that already covers the correction. Write a procedure before a
   skill. Create a skill only if people rebuild the same steps each time, and a check
   can separate a good result from a truncated one.
4. Otherwise propose one intervention, its expected benefit, and how to measure it.
   Record the cost today, the human help that is still necessary, the cost of
   maintenance, the team that uses and maintains the skill, and who updates the skill
   when the flow changes.

## Bundle evidence

For a bundle change, inspect every existing sibling under `references/`,
`scripts/`, `assets/`, and `agents/openai.yaml`, or record why a sibling is
intentionally unaffected. Checked-clean surfaces are evidence, not findings.

## Consumption and ownership

Distinguish a file's existence from selection or consumption through routing,
cross-skill calls, validators, tests, inventory, or sync. Keep generic
analysis-only review outside this creator.

## Lifecycle and retirement

Check compatibility, periodic maintenance, replacement, propagation, and
retirement readiness when the change affects them. Retirement must leave no
hollow references or unmanaged catalog fallout.

## Propagation and proof

Name each affected inventory, sync, validator, and test surface. A report or
output-contract change propagates to three surfaces: the SKILL.md contract,
`agents/openai.yaml`, and the paired `.github/agents/<name>.agent.md` when one
exists. Prefer the smallest deterministic proof and record unavailable proof
as a gap.

## Evaluation selection

Classify each candidate branch as applicable, skipped, or blocked. Objective
file transformations and fixed workflows use executable checks. Subjective
writing, design, and judgment work use human review. In a model run, a new skill is
compared with the same task without it, a revision with the frozen snapshot.

| Change surface | Required evidence |
| --- | --- |
| Frontmatter, metadata, paths, references | Parsed structural validator |
| Script, CLI, parser, generator | Executable test with fixtures |
| Stable public output | Producer and consumer test |
| LLM routing or trigger | Executable resolver or concrete evaluation cases |
| Mandatory rule moved behind a conditional reference | Treat as behavioral reachability change and evaluate the affected branch |
| Subjective instructional prose | Human review with an explicit evidence gap when runtime evaluation is unavailable |
| Rework that preserves behavior | `check_rework.py` and concrete evaluation cases |
| Only typos, links, or formatting | Markdown and token validation only |

Raw instructional wording is not an executable or evaluable seam. Do not
manufacture wording tests when a change has no parser, executable consumer,
public protocol, or concrete evaluation case.

## Evidence and human review

For each applicable branch, record the prompt or fixture, expected and observed
behavior, review method, and status. Present subjective outputs to the user
before changing them from agent judgment alone. Generalize feedback; do not
optimize only for sampled prompts.

## Iteration stop conditions

Stop when the accepted prompts and validators pass, the user accepts subjective
outputs, or another iteration adds no decision-relevant evidence. Keep required
evidence gaps visible in the report.

## Portability and invocation contract

`SKILL.md` frontmatter allows only `name`, `description`, `metadata`, `license`,
and `compatibility`. `name` matches the bundle directory name. Invocation
policy goes to `agents/openai.yaml` under
`policy.allow_implicit_invocation`. Provenance fields (`source`, `risk`,
`date_added`, and `revision`) go under `metadata`. The validator blocks
non-portable fields.

Write each frontmatter value so strict YAML reads it as one string. Wrap the
whole value in double quotes, or use a `>-` folded block, when it contains a
colon followed by a space, ends with a colon, contains a space followed by
`#`, or starts with a YAML indicator such as `` ` ``, `@`, `%`, `&`, `*`,
`!`, `#`, `-`, or `?`. Trigger-first
descriptions often hit this with a list after a colon, for example
`Use when the problem is X: A, B, or C.` Copilot then reports
`mapping values are not allowed` and skips the skill. A lenient host parser
can accept the same file, so a host validator pass is not proof;
`scripts/check_skill_frontmatter.py` is the gate.
