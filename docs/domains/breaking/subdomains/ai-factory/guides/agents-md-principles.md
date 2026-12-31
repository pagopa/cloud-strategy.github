# Principles Behind AGENTS.md

Read this guide before you change the root `AGENTS.md`. It lists the 24 pstack
principles that the user chose to keep, and the current rules that already serve
them.

`AGENTS.md` will contain one short rule for each principle, in our own words. See
[Size And Grouping](../specs/ai-factory-roadmap/agents-analysis.md#size-and-grouping).

## Before You Change AGENTS.md

1. Name the principle that the new or changed rule serves. If there is none,
   state the reason for the rule.
2. Look for a current rule that says the same. Merge with it instead of adding a
   second one.
3. If a tool can enforce the rule, use the tool. If the rule is a method, put it in
   its skill.
4. Compare the size before and after. The file was 2,133 tokens on 2026-12-31. If
   it grows, state what the user gets for it. The limit is 4,000 tokens.
5. Use the pstack name. If there is none, use a name from [our
   principles](#our-16-principles). For a pstack principle, write the rule in our
   own words. Do not copy pstack text or its license into `AGENTS.md`.

## The 24 Principles

The source is
[pstack](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack/skills)
at commit `af458a9`, by Lauren Tan, MIT license. The second column is our summary.
The full text of each principle is in `principle-<name>/SKILL.md` there. The last
column gives the section of the current `AGENTS.md`. `None` means that no rule
serves the principle today.

### Core

| Principle | What it asks | Current rules |
| --- | --- | --- |
| Laziness Protocol | Make the smallest change that solves the problem | Build Simple And Surgical |
| Foundational Thinking | Choose the data structures before the logic | None |
| Redesign from First Principles | Fit a new requirement as if it had always been there | None. Scope limits restrict it |
| Attack the Premise | After two failed fixes, test the idea that they share | None |
| Subtract Before You Add | Remove dead code first, then build | None. Old problems are only reported |
| Minimize Reader Load | Reduce the layers and hidden state that a reader must follow | None |
| Outcome-Oriented Execution | In a planned migration, go to the target without throwaway steps | None |
| Experience First | Prefer the result for the user to easy implementation | None |
| Exhaust the Design Space | For a new kind of decision, compare two or three prototypes | None |
| Build the Lever | Build the tool that does or proves the work | None |

### Architecture

| Principle | What it asks | Current rules |
| --- | --- | --- |
| Model the Domain | Put branches and repeated assumptions into one model | None |
| Boundary Discipline | Validate at the system boundary and trust internal types | Build Simple And Surgical |
| Type System Discipline | Make invalid states impossible to represent | None |
| Make Operations Idempotent | Reach the same state after a retry or a crash | None |
| Migrate Callers Then Delete Legacy APIs | Move the callers and delete the old API together | Boundaries, for the list of callers |
| Separate Before Serializing Shared State | Remove sharing before you add locks | None |

### Verification

| Principle | What it asks | Current rules |
| --- | --- | --- |
| Prove It Works | Check the real result, not a proxy | Prove With Checks |
| Fix Root Causes | Correct the first place that went wrong | Prove With Checks |
| Sequence Verifiable Units | Use small steps, each with its check | Think Before Coding |
| Test Behavior, Not Implementation | Test what users of the code can observe | None |
| Explain the Number | Know what a measurement shows before you use it | None |

### Delegation

| Principle | What it asks | Current rules |
| --- | --- | --- |
| Guard the Context Window | Keep large output out of the main thread | Think Before Coding |
| Never Block on the Human | Continue on reversible work, then present the result | Think Before Coding, which stops more often |

### Meta

| Principle | What it asks | Current rules |
| --- | --- | --- |
| Encode Lessons in Structure | Replace a repeated instruction with a control | Prove With Checks |

## Our 16 Principles

These names organize the rules that have no pstack principle. The user
accepted them on 2026-12-31. The last column gives the section of the current
`AGENTS.md`.

| Family | Principle | What it asks | Current rules |
| --- | --- | --- | --- |
| Authority And Scope | Order of Authority | Follow the user first, but never against a `Never` rule. Then the most specific policy wins | Scope And Precedence |
| Authority And Scope | One Primary Owner | Keep one owner for each decision | Scope And Precedence |
| Authority And Scope | Stay in Scope | Change only what the request needs | Think Before Coding, Build Simple And Surgical |
| Safety | Never Means Never | Accept no exception to a `Never` rule | Boundaries |
| Safety | Keep Secrets Out | Write no secret in code, history, or replies | Boundaries |
| Safety | Protect Shared Work | Do not force-push or delete the work of others | Boundaries |
| Safety | Commit Only on Request | Commit only if the current request says so | Boundaries |
| Safety | Protect Imported Skills | Edit one only if the user asks for that exact skill | Boundaries, Protected Skill Boundary |
| Skill | Find the Real Skill | Follow links to the real `SKILL.md` | Skill Resolution |
| Skill | Report the Missing Skill | Name the blocker, and do not invent the content | Skill Resolution |
| Core | Match Effort to Risk | Use a small process for a small change | Think Before Coding |
| Communication | Lead with the Outcome | Start with the result, and include the risks | Human-Facing Responses |
| Communication | Follow the Requested Format | Use the format of the user before our defaults | Human-Facing Responses |
| Communication | Create Artifacts Only When Needed | Add no file that the task does not need | Human-Facing Responses |
| Communication | Leave a Restart Point | Give a prompt to continue in another session | Human-Facing Responses |
| Communication | Write Plain Technical English | Write short and clear repository prose | Placement And Authoring |
