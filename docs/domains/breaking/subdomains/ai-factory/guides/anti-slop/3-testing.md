# 3. Testing

**Slop it stops.** "It works", with green tests that would stay green if the code were
wrong.

**Question.** Which defect would leave this test green?

## Pieces

| Piece | Use it when | Must fail | Must pass | Here |
| --- | --- | --- | --- | --- |
| Failing test before the fix | Each bug fix | The test on the old code, for the expected reason | The test on the new code | In `AGENTS.md` and skills. No tool that checks it was found |
| Integration and end-to-end tests | The user crosses more than one part | A part that is wrong only when joined | The full path, from input to result | pytest is present. The balance is not assessed |
| Snapshot, expect, and golden files | The output has a fixed form | A changed column order | The output matches the approved file, including the column order | Two expected-output files in one skill. Other use not assessed |
| Contract test | Two parts share an interface | A changed cursor format | Both sides read the same format | Not assessed |
| Property test | The input space is large | A generated value that breaks the rule | All generated values, plus one known result | Not found |
| Fuzzing | Unexpected input can reach the program | An input that blocks the program | The program rejects it cleanly | Not assessed |
| Model-based test | The order of the actions matters | A jump from rejected to completed | Each valid sequence | Not assessed |
| Differential test | A rewrite or a migration | A result that differs from the reference | Same input, same result | Not assessed |
| Mutation test | A small and critical module | A changed limit that no test finds | Each relevant mutant is found | Not found |
| Feature Map and proof in the running product | A person uses the product | "Tests pass" while the page shows an error | The expected result appears in the running product, with path, version, data, and evidence recorded | Not assessed |

A property alone can be weak. A discount function that always returns zero satisfies
"the final price is between zero and the start price". Add one known result.

If the data for a proof is missing, record "not run" and what is needed. A skipped
proof is not a green one.

## Tool Or Skill

| Goes to a tool | Stays in a skill |
| --- | --- |
| Run the tests and stop on a failure or a skipped tool | Which behavior needs a proof |
| Generate inputs, sequences, and mutants | Which property is true for this domain |
| Compare the output with the golden file | Whether the new output is correct |
| Prepare the data and collect the logs with a script | Which path of the Feature Map fits this change |

Lauren recommends one kind of skill here: a verification skill for the product. In the
AI-DLC source, it reads the Feature Map, checks the prerequisites, runs the path, and
returns the evidence.

## Setup Skill

Proposal, decision D14: it installs the test runner. For a product with a user
interface, it also adds an empty Feature Map. It cannot write the tests, because they
need knowledge of the product.

## Source And Open Points

- Source: sections 5.1, 5.2, 5.4 to 5.7, and 7.3.
- Open: how to test Bash. See the
  [conflicts](../../specs/ai-factory-roadmap/setup-skill.md#conflicts-to-resolve).
- Open: Lauren starts from verification. The draft roadmap starts from static controls.
