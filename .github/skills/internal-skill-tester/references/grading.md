# Grading

Keep grading criteria independent from the outputs under review. When the
evidence is weak or ambiguous, the assertion fails.

## Verdicts

- Inspect the produced files and state, not only the transcript describing
  them. Verify factual claims, required process, and output quality.
- Treat superficial or coincidental matches as failures. Ask whether the cited
  evidence proves the assertion and whether the assertion separates correct
  work from a plausible mistake.
- If an assertion cannot be observed in the answer or the files, fail it and
  report the defect to `/internal-skill-creator`. Do not edit the eval pack.
- Give no partial credit within a critical assertion. Report whether each
  frozen assertion passes and link the evidence used to decide.
- If a result passes while a critical assertion fails, classify the run as
  failed. Do not let an overall score conceal that failure.

## Comparing outcomes

Interpret paired configurations one assertion at a time:

- Passing in both configurations does not show that the skill made a
  difference. The task may not need the skill, or the assertion may be too
  easy.
- Failing in both configurations points to a broken case, an unavailable
  capability, or a task beyond the tested system. Diagnose before claiming a
  skill effect.
- High variation across repeats indicates instability. Keep the individual
  outcomes visible instead of averaging the variation away.
- A faster or shorter response is not an improvement when it drops required
  work. Report time, tokens, or cost only if the host printed them.

Order the comparison by critical correctness and contract violations first,
then output quality. No average may hide a critical failure.

## Human judgment

Ask the user to resolve a disagreement between the judge and the observed
answer. Preserve both the disagreement and its resolution.

For repeat runs, use `prepare --repeats <number>`. If a case could not use a
separate session or the intended host, label its evidence as less rigorous.
