# Issue tracker: Local Markdown

Use the repository's placement contract for local specs, incoming issues and
temporary implementation tickets. Where no placement is configured, use the
local defaults below.

## Conventions

- For local defaults, use `.specs/<feature>/spec.md`, `.issues/<slug>.md`,
  and `tmp/.issues/<feature>/<NN>-<slug>.md`. Insert declared Area and Topic
  before the feature for specs and tickets when they apply.
- Use configured `Status:` roles and append comments under `## Comments`.

## When a skill says "publish to the issue tracker"

- Read applicable repository policy and any relevant configuration, including
  `docs/agents/issue-tracker.md` for tracker records when present. Honor explicit
  references and configured paths or trackers first, only for the artifacts
  they govern. Ask before writing when those destinations conflict.
- For layout adoption, read root `AGENTS.local.md` when present, otherwise
  root `AGENTS.md`. Only the exact line `Knowledge layout: internal-v2-knowledge`
  declares adoption. Report a mention without that declaration as not adopted.
- If the selected policy declares adoption, resolve placement
  through `internal-v2-knowledge` for the artifact type and responsible scope.
  Use the policy's placement reference or read the available skill's
  **Artifact placement** section directly when invocation is unavailable.
  If the contract or scope cannot be resolved, report the gap before writing.
- Without adoption, use the local defaults below without requiring a
  knowledge skill.
- Without a configured tracker or adopted knowledge layout, use local
  Markdown without running Setup. Setup must record existing placement
  references and tracker choices before proposing any new configuration.
  Store specs at `.specs/<feature>/spec.md`, incoming issues at
  `.issues/<slug>.md`, and implementation tickets at
  `tmp/.issues/<feature>/<NN>-<slug>.md`. Insert the declared Area and Topic
  before the feature for specs and tickets when they apply. In the local
  fallback, use the requested triage role as `Status:` when no labels are
  configured.
- Search the selected destinations for existing records, recursively within
  the default spec directory for local fallback. Exclude templates, examples
  and paths with underscore-prefixed segments. Report ambiguous matches.
- Start ticket numbering at `01` per feature. Link each ticket to the approved
  durable spec or equivalent source for requirements and acceptance criteria.
  Preserve record bodies, numbers and references. Do not stage, commit, delete,
  move or duplicate existing records automatically.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Wayfinding operations

Used by `/mattpocock-wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `tmp/.wayfinder/<effort>/map.md` (the Notes / Decisions-so-far / Fog body).
- **Child ticket**: `tmp/.wayfinder/<effort>/issues/NN-<slug>.md`, numbered from `01`, with the question in the body. A `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:` line records `claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file it lists is `resolved`.
- **Frontier**: scan `tmp/.wayfinder/<effort>/issues/` for files that are open, unblocked, and unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then append a context pointer (gist + link) to the map's Decisions-so-far in `map.md`.
