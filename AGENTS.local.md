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

### Issue tracker

Specs and incoming issues are durable; implementation tickets are temporary.
See `docs/agents/issue-tracker.md` for scoped paths and required migrations.
Wayfinder maps, tickets, and analysis assets share
`tmp/.wayfinder/<analysis-slug>/`.

### Triage labels

Use the default canonical triage labels for local issues. See `docs/agents/triage-labels.md`.

### Domain docs

This repository uses the multi-context domain documentation layout recorded in
`CONTEXT-MAP.md`. Use [`docs/README.md`](docs/README.md) to map strategic and
tactical knowledge to its owner. See [`docs/agents/domain.md`](docs/agents/domain.md)
to select the relevant domain context.

This file applies only to this standards repository. Do not treat these rules
as consumer-repository defaults without an explicit sync contract change.

## Standards Repository Role

- This repository owns the shared Copilot customization baseline, governance
  contracts, catalog automation, source-side sync tooling, and the source
  content used to generate the global home agent baseline.
- Source-managed AI assets live mainly under `.github/`.

## Standards Repository Validation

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
