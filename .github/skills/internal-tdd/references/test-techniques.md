# Test Techniques By Risk

The posture says when to write the check. This file says which kind of check can
find the defect. It names no tool: use the one that the repository already has.
If there is none, the language skill can name a library that the test imports.

## Choose

1. Name the defect to find, and one wrong result that would still look right, such
   as the correct total with one record repeated.
2. Take only the rows whose risk exists in this change. Leave a row out if its last
   column is true. If no row is left, use a few direct examples.
3. Pick the smallest case that separates the right result from the wrong one, at the
   lowest test level that can find the defect: unit for a wrong rule, integration for a
   wrong connection, contract for two sides that disagree, end-to-end for a wrong path
   of the user.

| Risk | Technique | Do not use it when |
| --- | --- | --- |
| A limit or a page size | Exact results for zero, below, at, and above the limit, and for a last page that is not full, such as 0, 18, 50, 51, and 347 | The behavior has no limit |
| A rule for many inputs | Property test, plus one known case. Check that a wrong function, such as one that always returns zero, does not pass | There are few values: use a table of cases |
| A state with allowed and forbidden steps | State test. After a refusal, the state is unchanged | The state has no transitions |
| A long sequence of operations | Model-based test. Compare with the model after each step | The sequence is short and fixed |
| A rewrite that must keep the behavior | Differential test: old and new version on the same input, plus one known case from the requirement. If they differ, the requirement decides: the old version is not always right | The behavior must change |
| Two parts that agree on a format | Contract test, such as how both sides use the cursor of the next page | Both parts change together in one module |
| A large generated output | Golden file, with the reason for each update | A few exact assertions are enough |
| A parser of external input | Fuzzing. Keep the smallest failing case. Check if the defect already existed | The input is trusted and small |
| A green test that may be weak | Mutation testing on a small critical module. Examine each surviving mutant: not all show a gap | The target is the whole repository: it is too slow |
| Wrong connection between correct parts | Integration or end-to-end run of the real application, started with its documented procedure | The logic is pure |
| Dependence on time, order, or concurrency | Two requests at the same time, record and replay, or a simulation with a fixed random seed and event order | The code has no shared state |
| A result that can be partial | Invariant at runtime, such as expected records equal to written records | The result cannot be partial. An atomic write can still be incomplete |
| A critical rule, concurrent or not | Formal technique chosen by question: states, proof, constraints, or contracts. Declare its assumptions, and test the released system separately | The code is ordinary |

## With every technique

A technique does not replace direct assertions on the result and on the rollback.

- Act through the public interface. Calculate the expected result without the
  code under test.
- A known case has a literal input and a literal expected result: a formula alone is not
  a known case. If a missing value decides the expected result, ask for it. An example
  value is only an illustration.
- Put the defect back, such as one ID replaced with a repeated one, and see the check
  fail.
- Compare the exact records and how many times each one appears. If the order
  matters, read it in the result that the user sees.
- After a refusal or an error, such as a change by a read-only user, check that the
  stored data is unchanged. Read saved data in a new session and compare the value. If
  a page shows it, open the page again.
- If the change touches the start, the schema, or the saved data of an application with a
  database, start it with its documented procedure on an isolated database. Check the
  migrations, and start once with an incomplete schema.
