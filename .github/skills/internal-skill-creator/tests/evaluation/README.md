# Internal Skill Creator Evaluation

`evals.json` is the fixed structural and behavioral case pack for the creator.
Case specifications are `generated` or `not-run`; no runtime run records exist. `generated`,
`not-run`, and `blocked` describe specification evidence state. `passed` is
only available in a separate run record after an observed, graded run.
The delegation cases cover trivial work and open decisions, which stay with the
parent. `internal-subagent-contract` owns the brief and result checks.

## Validate

From the repository root, run:

```bash
python3 .github/skills/internal-skill-creator/scripts/check_eval_pack.py \
  .github/skills/internal-skill-creator/tests/evaluation/evals.json \
  --bundle-root .github/skills/internal-skill-creator \
  --skill-name internal-skill-creator --format compact
```

The host validator may check the same pack when the host provides that gate.
The bundle checker remains usable without the host tool.

`C-FRONTMATTER-YAML` uses `fixtures/frontmatter-valid.md` and
`fixtures/frontmatter-defective.md`; `tests/test_frontmatter_checker.py`
asserts that `scripts/check_skill_frontmatter.py` accepts the first and
rejects the second.

## Runtime evidence

No runtime run record is included. Model runs belong to `internal-skill-tester`
and require explicit user approval. Until a run exists, the cases provide
structural coverage only.
