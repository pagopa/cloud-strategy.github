# 5. Runtime

**Slop it stops.** A partial or wrong result in production that looks like a success.

**Question.** What can we know only when the real system runs?

## Pieces

| Piece | Use it when | Must fail | Must pass | Here |
| --- | --- | --- | --- | --- |
| Assertions and invariants | A wrong state can continue without an error | A repeated cursor, recorded as a failed export | A complete export | Not assessed |
| Deterministic simulation | Errors depend on time or order | The same seed gives the same failure | The same seed passes after the fix | Not assessed |
| Record and replay | A failure is hard to repeat | The recorded events give the failure again | The same events pass after the fix | Not assessed |
| Tracing and metrics | A failure crosses several parts | A failure with no trace | One trace from request to result | Not assessed |
| Feature flag | A new path must be easy to stop | The flag is off and the new path still runs | The flag stops the new path | Not assessed |
| Canary release | An error would reach all users | Worse errors or times in the small group stop the release | Equal or better values allow the next step | Not assessed |

A local proof is not a production proof. If only the local behavior is confirmed, say
so and leave the production check open.

For Terraform, the closest native forms are preconditions, postconditions, and
`check` blocks. This is our own mapping, not Lauren's.

## Tool Or Skill

| Goes to code or a tool | Stays in a skill |
| --- | --- |
| Stop when an invariant is false | Choose the invariants that matter |
| Compare the errors of two versions | Decide the size of the first group and when to stop |

`internal-devops-core-principles` owns the judgment on releases today.

## Setup Skill

Proposal, decision D14: it reports what is missing. Each piece is normal work on the
product.

## Source And Open Points

- Source: section 5.8.
- Open: which of our repositories run a product that needs this family.
