# Review Lenses

Use this vocabulary to calibrate evidence, materiality, and confidence. Keep
observations, inferences, findings, and unknowns distinct.

## Evidence status

- `direct observation`: the target or governing surface directly shows the
  relevant fact.
- `supported inference`: the fact is not stated directly, but the available
  evidence supports the conclusion.
- `evidence gap`: the available evidence cannot establish or rule out the
  concern. Keep the concern qualified until verification provides support. It
  goes in the evidence gaps section, never in a finding.

## Evidence outcome

Report one evidence outcome separately from the review verdict:

- `MATERIAL CONCERNS SUPPORTED`: the review has adequate support for at least
  one material finding.
- `NO MATERIAL CONCERNS FOUND`: the review has adequate evidence for the
  declared scope and supports no material concern.
- `INSUFFICIENT EVIDENCE TO ASSESS`: one or more decisive questions remain
  unassessed. This does not erase a supported finding; when both occur, retain
  `MATERIAL CONCERNS SUPPORTED` and list the unassessed question as an evidence
  gap.

## Severity

Severity describes the consequence if a supported concern remains unresolved:

- `critical`: severe harm, unsafe control, or major loss of accountability.
- `high`: serious contract break or likely user-visible or decision-impacting
  consequence.
- `medium`: meaningful weakness or plausible regression.
- `low`: limited clarity, maintainability, or validation weakness.

Rate the consequence for the declared use of the artifact, not how certain or
how visible the fact is. First ask whether the reader would decide or act
differently because of the concern. If not, it is at most `low`: report it as a
`low` finding or as a note.

Do not assign severity to a purely speculative concern.

## Confidence

Confidence describes evidence strength and is separate from severity:

- `verified`: direct evidence proves the concern.
- `likely`: evidence strongly supports the concern.
- `plausible`: the concern is credible but needs verification.
- `speculative`: the concern lacks direct evidence and remains an evidence gap.

Do not emit a speculative concern as a material finding.

## Verdict

`SKILL.md` defines the four verdicts and their order. The verdict and the
evidence outcome are reported independently. When a supported blocking defect
and a decisive evidence gap coexist, list the gap separately.

## Recommendations

The finding fields are defined in `SKILL.md` and shaped in
[`report-layout.md`](report-layout.md). Recommendations describe the
decision-relevant outcome and expected verification. They do not provide
replacement artifact content or perform the follow-up. A speculative concern
stays an evidence gap until its evidence status improves.
