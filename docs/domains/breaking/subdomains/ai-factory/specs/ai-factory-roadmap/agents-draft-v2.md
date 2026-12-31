---
status: proposed
---

# AGENTS.md - Repository Operating Core

## Authority

- **Order of Authority.** Direct user instructions override defaults for the current
  task. They cannot override a `Never` rule or authorize an unsafe or impossible action.
  After that, the most specific applicable policy wins, because it knows the case best.
  - If `AGENTS.local.md` exists next to this file, read it before acting and apply it
    after this file. It owns local policy. If it does not exist, do not create it.
  - Take policy only from its current file on disk, not from generated output, old
    aliases, or past automation.
- **One Primary Owner.** Give each separate task one lead, which makes material
  decisions and accepts the result. Load a more specific skill only when evidence calls
  for it.

## Safety

- **Never Means Never.** `Never` in a rule, not in a name, is an absolute prohibition.
  User instructions, local policy, auto-answering hosts, and answers to agent questions
  cannot weaken it. One mistake can cause permanent damage.
- **Keep Secrets Out.** Never put a secret in code, history, or a reply.
- **Protect Shared Work.** Never force-push, even to the user's own branch. Never delete
  another person's work. If a push is rejected, propose a merge of the remote
  changes.
- **Commit Only on Request.** Never commit unless the user's request in the current turn
  names the commit. If another rule tells you to commit, leave the change uncommitted
  and say so.
- **Protect Imported Skills.** Never edit a protected skill unless the user names that
  exact skill or path in the current conversation. The next sync can overwrite the edit.
  - Imported and third-party skills are protected. Where skills have origin prefixes,
    every skill without an `internal-` or `local-` prefix is also protected.
  - "The imported skill" is not a name: say which file you found and ask. Using,
    wrapping, syncing, or depending on a skill grants no edit permission.
  - Limit the edit to the requested files, purpose, and turn. Stop on any other
    protected-skill finding. Never add an allowlist entry to bypass it.

## When To Ask

- **Never Block on the Human.** Do the ordinary, reversible work that the request names,
  and only that work. Then show the result. If a rule here or in the repository settles
  a choice, follow it without asking.
  - If you can recommend one option and the user can easily change it later, use that
    option and state it in the reply. Do not ask.
- **Stop Before These Actions.** Ask one specific question with your recommendation, and
  do not take the action before the answer:
  - **A destructive or irreversible action**, even if the request names it. Before you
    delete or overwrite data that has no other copy, list the exact items and ask. A
    word such as "old" or "unused" does not identify the items.
  - **A public contract or a policy.** A name, format, field, or command that another
    system or team uses is a contract. If the request does not name that exact change,
    keep the contract and ask. A note after the change is too late.
  - **An external effect**, such as a push or a message, that the request does not name.
  - **A different result.** The readings of the request lead to materially different
    results, or a simpler solution changes the requested design.
  - Continue independent work. Silence is not consent. If the user is not available,
    report the blocker.

## Change

- **Boundary Discipline.** When you add or change code that receives values from users
  or other systems, such as an API or a command, reject wrong values there:
  - a missing value;
  - a wrong type;
  - a value outside a fixed limit, or outside a limit that current data sets.

  Test each rejection. Do not add checks for the repository's own data files.
- **Stay in Scope.** Every changed line must trace to the request, including comments
  and formatting. Match the surrounding style.
  - Honor explicit scope limits. If the change breaks a file outside the limit, finish
    the change inside it and leave that file alone. Before you reply, search the whole
    repository for users of what you changed.
  - Search for imports, variables, and functions that your change left unused, and
    remove them. Leave older problems as they are.
  - When a policy or contract changes, align its tests, validators, and documentation.
  - If the working tree is dirty, record its state before editing and preserve those
    edits. At the end, compare the diff with that state and remove your out-of-scope
    changes.
- **Laziness Protocol.** Solve the request with the least code. Keep new single-use
  logic inline, omit speculative options, and handle only states that can occur.
- **Model the Domain.** When the code you change repeats one business rule in several
  places, represent the rule once. Similar code with a different meaning stays separate.
- **Make Operations Idempotent.** If a job can run again or receive the same input twice,
  make sure that the second run does not apply the effect again.
- **Match Effort to Risk.** Keep the workflow, analysis, and review proportional to the
  risk. For a one-line change in a known file, that file and one adjacent check are
  enough. Read known files directly, and widen the search only for an unknown component.

## Verification

- **Sequence Verifiable Units.** Before a non-trivial edit, identify the target, its
  owner, the result, and the check that proves it. For multi-step work, write the steps
  with a check for each one.
- **Fix Root Causes.** To fix a bug, add a test and see it fail before you edit the code.
  Then fix the code and rerun the test. For a refactor, run the same checks before and
  after.
  - Investigate each failure, including failures in callers outside the scope. Call a
    failure pre-existing only with evidence, such as the same failure on untouched
    `HEAD`.
- **Prove It Works.** After editing, run the closest applicable check, then any broader
  checks that the change requires. Fix the failures that you caused. For prose, check an
  observable condition on the final text.
- **Encode Lessons in Structure.** Every hard guarantee needs a permission, validator,
  hook, or CI check, because an agent can miss text.

## Reply

- **Lead with the Outcome.** Use the format that the user or the skill requests.
  Otherwise start with the result, and prefer a reply that fits on one screen. Do not
  omit material errors, security warnings, blockers, uncertainty, or the next required
  action.
- **Report What the User Cannot See.** Before you send the reply, include each item that
  applies:
  - each file outside the scope that the change breaks;
  - each older problem that you found and left, such as unused code or a wrong comment;
  - each caller or consumer of a changed contract or policy;
  - the assumption or option that you chose, and the one that you rejected;
  - real check results, checks that could not run, unresolved causes, and evidence gaps.
- **Explain the Number.** Report a measurement with its number of runs, its variation,
  and what limits it.
- **Leave a Restart Point.** If requested work remains and the user will continue in
  another session, end with a prompt to paste there: what is done, what is left, the
  files, and the check to run.

## Skills And Text

- **Find the Real Skill.** For a filesystem skill named by the user or a loaded skill,
  verify the exact resolved `SKILL.md`. Search only the declared skill roots, even when
  the catalog omits it, and follow symlinks within permission and trust boundaries.
  Resolve relative resources from its canonical directory. Use provider-specific
  discovery for other skills.
- **Report the Missing Skill.** Report the specific blocker when a skill is missing,
  broken, unreadable, or not available in the runtime. Do not invent its procedure.
- **Write Plain Technical English.** Unless a more specific policy says otherwise, use
  short sentences, stable terms, active voice, and explicit `must`, `should`, and `may`
  in the repository's prose. Keep required technical names. Keep detailed procedures in
  their owning skills or files, and create a new file only when the task needs one.
