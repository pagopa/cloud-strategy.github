# 1. Codebase Shape

**Slop it stops.** The agent copies what it finds. A bad example, a loose type, or a
second way to do the same thing comes back in the next change.

**Question.** Can the wrong change become impossible, or at least harder than the
right one?

## Pieces

| Piece | Use it when | Must fail | Must pass | Here |
| --- | --- | --- | --- | --- |
| Types that make invalid states impossible | Two fields can contradict each other | A request that is approved and rejected | A request with one allowed state | Not assessed |
| Refinement types | A checked value travels through many functions | A raw page size passed to the pagination | A page size validated at the entry | Not assessed |
| Deep module with one public entry | Two callers repeat the same rule or sequence | A caller that must know the internal order | The caller uses one operation and does not know the internal order | Not assessed |
| Clear boundaries and fixed places for files | Code from one area appears in another | A UI file that imports the HTTP client | The service that owns the HTTP client imports it | Not assessed |
| Codemod on the syntax tree | The same change is needed in many files | An old call with a different layout remains | Each target call is migrated, whatever its layout. The same name in another context is unchanged | Not assessed |
| Removal of dead code and old APIs | The old way still exists after a migration | A new use of the old API | Supported paths still work | Dead code: tried on Python, no findings. Old APIs: not assessed |

Types do not validate data from the network. Check that data at the entry too.

## Tool Or Skill

| Goes to a tool | Stays in a skill |
| --- | --- |
| Which import is allowed | Where to put the boundary |
| Which states the type allows | Which states the domain has |
| Whether an old API is used again | Whether the old API can be removed |

Example from our skills. `internal-python-project` says: "Give each shared domain rule
one decision point". A tool can block an import that goes around that point. Only
judgment can say that two pieces of code are the same rule.

## Setup Skill

Proposal, decision D14: it reports the shape problems and installs the import and
dead-code checks from [static analysis](2-static-analysis.md). It does not refactor.

## Source And Open Points

- Source: sections 4.3 and 7.2.
- Open: who starts the refactoring that the report suggests.
