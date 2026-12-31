# AGENTS.local.md - Repository-Local Policy

- Do not duplicate skill-owned paths, templates, workflow states, or command
  examples in this file.
- Keep volatile inventory out of this file; `.github/INVENTORY.md` owns the live
  catalog for this repository.

## Purpose

- Keep standards-repository-only policy separate from the shared baseline.
- Keep architecture and local context in `docs/` knowledge documents.

## Repository Precedence Extensions

- `AGENTS.md` owns repository-wide precedence, boundaries, and tactical
  defaults. `.github/INVENTORY.md` owns the exact live GitHub Copilot catalog.
- `.github/instructions/**` contains platform-native Copilot projections.
  Portable agents must not load those files manually as portable policy.

## Repository Skill Routing

- Route executable or evaluable behavior changes through `/internal-tdd` before
  implementation; that skill owns test posture and sequencing.
- Route GitHub work by deliverable: workflows, composite actions, and failed
  runs to `/internal-github-actions`; pull-request lifecycle to
  `/internal-github-pr`; repository and organization controls, identity,
  runners, and rollout evidence to `/internal-github-platform`.
- Route current Copilot or MCP platform documentation needs to
  `/internal-copilot-docs-research`.

## Repository Navigation And Placement

- When `graphify-out/graph.json` exists, use `graphify query "<question>"` for
  questions about architecture, structure, components, or where to add or find
  code. Use `graphify path "<A>" "<B>"` for relationships and
  `graphify explain "<concept>"` for one concept. Skip the graph for questions
  limited to known files or symbols.
- Use `graphify-out/wiki/index.md` for broad navigation. Read
  `graphify-out/GRAPH_REPORT.md` only for broad architecture review or when
  the commands above do not surface enough context. Read source files only to
  modify or debug specific code, when the graph lacks the detail, or when the
  graph is missing or stale. Type `/graphify` in Copilot Chat to build or
  update the graph.
- Treat `tmp/` as disposable support. Do not commit its contents.

## Agent skills

### Triage labels

Use the default canonical triage labels for local issues.

### Knowledge vault

Knowledge layout: internal-v2-knowledge

Use the [knowledge map](docs/README.md) to select the responsible scope.
Keep native code, tests, generators, scripts, `.github/`, and tracker
configuration in their existing locations.

Follow [Artifact placement](docs/knowledge-guide.md#artifact-placement).

This file applies only to this standards repository. Do not treat these rules
as consumer-repository defaults without an explicit sync contract change.

## Standards Repository Role

- This repository owns the shared Copilot customization baseline, governance
  contracts, catalog automation, source-side sync tooling, and the source
  content used to generate the global home agent baseline.
- Source-managed AI assets live mainly under `.github/`.
- Before you change `AGENTS.md`, read the
  [principles guide](docs/domains/breaking/subdomains/ai-factory/guides/agents-md-principles.md).
  Name the principle that each new or changed rule serves.

## Standards Repository Validation

- For one test path, run `.github/tools/.venv/bin/python -m pytest -q <path>`.
  The system Python has no PyYAML, and Ruff is in the same `bin` folder. For the
  full suite, run `make test`: it is parallel, and plain `pytest` is serial.
- Run `make token-risks` or
  `./.github/tools/run.sh detect-token-risks --root .` after changes that
  affect root policy or major AI assets in this repository.
- In comparative evaluations, report regressions separately from unmet
  improvement targets. Identify actual runs for every arm and mark any
  `not-run` cells. Do not infer a behavioral improvement from structural
  validation alone.

## Standards Repository Locality

- Repo-local planning, brainstorming, temporary analysis, and working artifacts
  stay outside `docs/` unless a narrower owner explicitly says otherwise.
- Consumer or target repositories own their local override layers after
  materialization.
- Skill bundles under `.github/skills/**` must be self-contained. Keep
  instructions, references, examples, fixtures, scripts, and `agents/openai.yaml`
  resolvable from the bundle itself; do not require bundle users to load
  guidance from outside the skill directory.
- Before completion, run `.github/tools/run.sh validate-skill-change-scope`
  without an allowlist, or with only the exact currently authorized bundle
  paths.

## Skill Test Boundaries

- Source wording in skills, prompts, references, and instructions is not itself
  an executable or evaluable seam.
- Validate parsed structure, public producer-consumer protocols, executable
  behavior, or concrete evaluation cases. Do not manufacture tests that assert
  instructional prose.
