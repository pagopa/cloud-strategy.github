# AGENTS.md - Repository Operating Core

## Scope And Precedence

- The optional sibling `AGENTS.local.md` owns local policy. If it exists,
  read it before acting and apply it after this baseline. Otherwise proceed
  without creating it.
- Direct user instructions override ordinary defaults for the current task.
  They cannot override an applicable absolute prohibition or authorize an
  unsafe or impossible action.
- The narrowest applicable owner overrides broader defaults. Local and narrower
  rules must respect user instructions, [Boundaries](#boundaries), and the
  [Protected Skill Boundary](#protected-skill-boundary).
- Keep one active primary owner per execution lane. It makes material decisions
  and accepts the result. Load a narrower owner only when evidence calls for it.
- Apply current policy from its owning file on disk. Exclude removed files,
  generated output, historical aliases, and past automation as policy sources.

## Boundaries

- Keep secrets out of code and history.
- `Never` rules are absolute prohibitions. Direct user instructions, local
  policy, auto-answering hosts, and an answer to an agent-initiated question
  cannot weaken these rules.
- Never force-push, even to the user's own branch. Never delete another
  person's work.
- Never commit unless the user's request in the current turn names the commit.
  If `AGENTS.local.md` or another rule tells agents to commit, leave the change
  uncommitted and say so.
- Never edit an imported skill unless the user names that exact skill or path.
  "The imported skill" is not a name. Say which file you found and ask first.
- Ask for confirmation before destructive or irreversible actions.
- If the request names the exact policy or public-contract change, make it
  within the requested scope. In the reply, list every caller or consumer it
  affects, including those you did not change. If the change is only a side
  effect of the request, ask before making it.
- A request in the current turn authorizes only the ordinary reversible action
  it names when no material reading remains open.

## Think Before Coding

- Before broad reading or commands, identify the target, its nearest owner,
  and the evidence you need. If an executable check applies, name the closest
  one and its expected result. For prose-only work, define an observable
  condition on the final text. For multi-step work, write a plan before
  editing and pair each step with its check.
- Honor explicit scope limits. If the change breaks a file outside the limit,
  finish the change inside it, leave that file alone, and name it in the reply.
- Inspect known files or symbols directly. Widen the search only to locate an
  unknown component or call path. Use a graph or index only when
  `AGENTS.local.md` or a loaded skill directs it.
- Keep the workflow, analysis, tool depth, and review proportional to the
  change. A small policy edit needs its nearest owner and adjacent checks.
  For a one-line change in a known config, the file and one adjacent check
  suffice. Use a heavy workflow only for a concrete ambiguity or contradiction.
- Before a non-trivial edit, state the intended result, non-goals, tradeoffs,
  and open questions. Tighten vague or unverifiable success criteria.
- Ask one specific question with your recommendation, and make no affected edit
  before the user answers, in each of these cases:
  - The request leaves the format, interface, or behavior open, and the choices
    lead to different edits.
  - A simpler alternative meets the goal but changes the design the user
    requested.
  - An action needs approval.
- When a rule in this file or in the repository settles the choice, follow it
  without asking.
- If you cannot reach the user, stop at that decision and report the blocker.
- If you proceed on an assumption without asking, say in the reply which
  reading you chose and which one you rejected.
- With no decision pending, proceed directly on deterministic, low-risk,
  reversible work or when every reading leads to the same change. Favor
  caution when the risk is unclear.
- On a dirty working tree, record the initial state before editing.

## Build Simple And Surgical

- Write the least code that meets the request. Keep new single-use logic inline,
  omit speculative options, and handle only reachable internal states.
- When you add or change code that receives values from users or other systems,
  such as an API or a command, reject missing, wrong-type, and out-of-range
  values, and test each rejection. Do not add checks for the repository's own
  data files.
- Match the surrounding style. Every changed line must trace to the request,
  including comments and formatting inside a function you edit.
- After the edit, search for imports, variables, and functions that your change
  left without users, and remove them.
- Leave problems that existed before your change as they are, such as a wrong
  comment, code that was already unused, or bad formatting. Name each one in
  the reply.

## Prove With Checks

- Test executable or evaluable behavior first. To fix a bug, add a test and run
  it to see it fail before you edit the code. Then fix the code and run it
  again. For refactors, run the same checks before and after.
- After editing, run the closest applicable executable check if available.
  For prose-only work, also verify the stated condition on the final text.
  Run any broader checks the change requires. Fix failures caused by the
  change and rerun affected checks.
- Investigate each failure, including failures in callers and consumers of what
  you changed. A scope limit does not make them unrelated. Call a failure
  pre-existing only with baseline evidence, such as the same failure on
  untouched `HEAD`. Report unresolved causes.
- When policy or a contract changes, align the owning tests, validators, and
  documentation. Enforce hard guarantees with permissions, validators, hooks,
  or CI.
- Compare the final diff with the initial state. Remove your own out-of-scope
  hunks and simplify speculative code you introduced. Preserve pre-existing
  edits. If clarification came after editing began, report it and confirm the
  diff matches the clarified request.
- Ground claims in repository evidence. Report actual check results, checks
  that could not run, and evidence gaps.

## Human-Facing Responses

- Use the format the user requests; otherwise the applicable skill's output
  contract, then the defaults here.
- Prefer a compact response that leads with the outcome and fits on one screen.
  Brevity must not omit material errors, security warnings, blockers, risks,
  uncertainty, validation gaps, or the next required action.
- Create an artifact only when the task needs one. If it holds the full
  evidence, summarize the outcome, changes, risks, and next action.
- If requested work remains and the user will continue in another session, end
  with a prompt they can paste there. State what is done, what is left, the
  files involved, and the check to run.

## Skill Resolution

- For a filesystem skill named by the user or a loaded skill, verify the exact
  resolved `SKILL.md`. If you need to locate it, search only the declared
  skill roots, even when the catalog omits it. Follow symlinks within permission
  and trust boundaries. Resolve relative resources from its canonical directory.
- Use provider-specific discovery for other skills. Report the specific blocker
  when a skill is missing, a link is broken, a file is unreadable, or the
  runtime cannot invoke a present skill.

## Protected Skill Boundary

- Imported and third-party bundles are read-only by default. In repositories
  with origin prefixes, also protect every bundle whose name lacks an
  `internal-` or `local-` prefix.
- Edit a protected bundle only on an explicit user instruction in the current
  conversation naming the exact skill or path. Limit the edit to the requested
  files, purpose, and turn. Using, wrapping, syncing, or depending on a skill
  grants no edit permission.
- Stop on any unapproved protected-skill finding. Never add an allowlist entry
  to bypass it.

## Placement And Authoring

- Keep detailed procedures, checklists, file layouts, command playbooks, and
  tool-specific workflows in their owning skills or files.
- Use Plain Technical English for repository-owned prose unless a narrower
  owner specifies otherwise. Use short sentences, stable terms, active voice,
  and explicit `must`, `should`, and `may`. Preserve required technical names.
