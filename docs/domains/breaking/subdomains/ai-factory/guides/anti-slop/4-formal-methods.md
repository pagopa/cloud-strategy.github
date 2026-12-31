# 4. Formal Methods

**Slop it stops.** An error that examples do not find, because it needs a rare order of
events or a rare input.

**Question.** Is the risk high enough to describe the rule in a model? Lauren uses this
family "for the parts that really need it"
([post, 2026-11-05](https://x.com/poteto/status/2118416074601545968)).

## Pieces

| Piece | Use it when | Must fail | Must pass | Here |
| --- | --- | --- | --- | --- |
| Statechart of the flow | A process has states and forbidden steps | A forbidden step, with the state unchanged | Each allowed step | Not assessed |
| Model checking, such as TLA+ | Concurrent steps share a resource | A model without the lock gives the resource to two owners | The correct model has no such order | Not assessed |
| Solver, such as Z3 | Rules combine and can conflict | Weak rules that allow a counterexample | The correct rules allow none | Not assessed |
| Proof, such as Lean or Coq | A property must be true for each input | A false property, which cannot be proved | The checked proof | Not assessed |
| Design by contract | A module has strict conditions for its caller | A call that breaks a condition | A call that respects it | Not assessed |

Record the model and its assumptions. A correct model does not prove that the real
system does the same.

A statechart needs no solver or proof tool. It can also feed the model-based tests in
[testing](3-testing.md). Lauren added statecharts to the list in a
[second post](https://x.com/poteto/status/2130052859177881847).

## Tool Or Skill

| Goes to a tool | Stays in a skill |
| --- | --- |
| Search for a sequence or a value that breaks the rule | Decide if the risk justifies a model |
| Check the proof | Choose the rule and the assumptions |

## Setup Skill

Proposal, decision D14: it only reports a risk that can justify this family. It
installs nothing.

## Source And Open Points

- Source: sections 5.5, 5.6, and 8.3.
- Open: decision D13. The draft roadmap now excludes this family for this repository.
