# Imported Skill Normalizations

This reference owns the imported-skill normalization policy for the
`local-agent-sync-external-resources` sync skill. The paired `SKILL.md` owns
the operator contract: modes, commands, workspace flow, TSV output, safety,
and validation. Content here describes what the candidate builder enforces per
declared source.

## Contents

- [Managed Skill Reference Normalization](#managed-skill-reference-normalization)
- [Managed Skill Frontmatter](#managed-skill-frontmatter)
- [Executable Python Normalization](#executable-python-normalization)
- [Guided Question Contract](#guided-question-contract)
- [Superpowers No-Commit Contract](#superpowers-no-commit-contract)
- [Superpowers Sibling Paths](#superpowers-sibling-paths)
- [Repository-Owned Skill Contracts](#repository-owned-skill-contracts)
- [Matt Pocock Local Issue Tracker Paths](#matt-pocock-local-issue-tracker-paths)
- [To Spec Testing Decisions Override](#to-spec-testing-decisions-override)
- [Matt Pocock Domain Knowledge Compatibility](#matt-pocock-domain-knowledge-compatibility)
- [Idea Refine Output Override](#idea-refine-output-override)
- [Single Implementation Plan](#single-implementation-plan)
- [Retired Plan Skills And Gateway Routing](#retired-plan-skills-and-gateway-routing)

## Managed Skill Reference Normalization

- A source may set `rewrite_skill_references: true` to rewrite slash commands
  and backtick skill references from declared upstream basenames to declared
  `canonical_name` values.
- `skill_reference_aliases` are source-local and point only at declared
  canonical names.
- Declare `writing-for-agents` in the Matt source's
  `backtick_skill_references`, so refreshes preserve the canonical
  `mattpocock-writing-for-agents` dependency in `mattpocock-retro`.
  Rewrite exact backtick names only; preserve compound names and unmanaged
  bundles. Verify fresh upstream input and repeat-run stability with
  `tests/scripts/test_candidate.py -k restores_retro_reference`.
- The `mattpocock-skills` source imports 24 bundles from the pinned release.
  Import the self-contained `skills/productivity/grilling` bundle directly as
  `grill-me`; omit the upstream redirect wrapper and do not publish a second
  interview entrypoint. Prefix the other 23 canonical names with `mattpocock-`.
- Use canonical slash reference rewriting to route `/grilling` to
  `/grill-me`. In Matt `SKILL.md` files, also redirect the exact double-quoted
  tool argument `"grilling"` to `/grill-me`. Keep `wayfinder:grilling` ticket
  labels unchanged. Apply the scope and convergence guardrail only to
  `grill-me`, including its chat-only round delivery rule.
- References to undeclared skills remain unchanged and are reported as
  unresolved dependencies.

## Managed Skill Frontmatter

- Normalize managed `SKILL.md` files for Codex and GitHub Copilot while
  preserving `/skill-name` references.
- Remove `disable-model-invocation` by default because it is not standard Codex
  skill metadata.
- Remove upstream `policy.allow_implicit_invocation` from `agents/openai.yaml`
  by default when the asset declares no `codex.allow_implicit_invocation`.
  Keep other `policy` fields, drop an empty `policy`, and leave metadata
  without that field byte-identical.
- Set `interface.display_name` in each synced `agents/openai.yaml` to the
  asset's canonical slug, so it follows renames such as `grilling` to
  `grill-me`. Leave `short_description` and other interface fields upstream.
- Apply `invocation_policy` generically per asset. Its fields are
  `copilot.disable_model_invocation` and `codex.allow_implicit_invocation`;
  do not hardcode per-asset exceptions.
- Apply Copilot and Codex invocation policies independently for each Matt
  asset. Keep `grill-me` model-invocable as the canonical interview entrypoint.
- Keep Codex model invocation allowed for `mattpocock-implement`,
  `mattpocock-research`, `mattpocock-setup-matt-pocock-skills`,
  `mattpocock-to-spec`, `mattpocock-to-tickets`, `mattpocock-handoff`, and
  `mattpocock-domain-modeling`. Their manifest entries must not declare
  `codex.allow_implicit_invocation`. `to-tickets` and `handoff` retain their
  Copilot `disable_model_invocation` setting independently.
- `superpowers-brainstorming` remains an independently declared exception:
  keep `disable-model-invocation: true` in `SKILL.md` and set
  `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.
- `tests/scripts/test_manifest.py` verifies that committed invocation metadata
  matches the manifest in both runtimes: declared skills carry their policy,
  and undeclared skills carry none. It checks metadata, not observed runtime
  selection.

## Executable Python Normalization

- A source may set `ensure_python_shebangs: true` to prepend
  `#!/usr/bin/env python3` to executable `.py` files without a shebang.
- The Anthropic source enables this normalization.
- Preserve existing shebangs, non-executable Python modules, and non-Python
  executables unchanged.

## Guided Question Contract

- Append the repository-owned bulk-question contract only to
  `superpowers-brainstorming`.
- Require numbered bulk question blocks. Every question includes a brief
  `Recommendation`, `Why`, and `Default if accepted`.
- Explicitly override upstream one-question-at-a-time pacing. A single
  remaining blocker is a numbered one-item block.
- Use a marker-based idempotent append, never a context-sensitive replay patch.

## Superpowers No-Commit Contract

- Append the repository-owned no-commit contract to the `SKILL.md` of every
  asset from the `obra-superpowers` source, between the
  `local-sync:no-commit` markers.
- The contract overrides upstream commit steps in the skill, its bundled
  prompts, and its scripts. Agents leave changes uncommitted, replace commit
  steps with validation and a `git status --short` report, and review
  `git diff <BASE>` instead of commit ranges.
- Every subagent brief dispatched from these skills must carry the contract.
  Only an explicit user request in the current conversation authorizes a
  commit.
- Leave bundled prompts and scripts byte-identical to upstream; the `SKILL.md`
  contract controls them. The only exception is the sibling-path rule below.
- Adding or changing this block changes the
  `superpowers-brainstorming` override `expected_content_hash`; recompute it in
  the same change.

## Superpowers Sibling Paths

- In every file of every `obra-superpowers` asset, including scripts, rewrite
  relative sibling-skill paths such as `../subagent-driven-development/` or
  `../../subagent-driven-development/` to the prefixed canonical directory
  name.
- Rewrite only a path segment that follows one or more `../` and matches the
  upstream directory name of a declared `obra-superpowers` asset. Leave every
  other byte unchanged.

## Repository-Owned Skill Contracts

- Express additive behavior, workspace, and output-path requirements as
  canonical-name-scoped, marker-based candidate normalizations.
- Each normalization replaces its own marked block, is idempotent, and
  preserves unrelated upstream content.
- Retain only the Matt Pocock Handoff, Teach, and Improve Architecture
  repository paths. Keep Handoff non-duplication wording as a canonical marked
  normalization rather than replay-patch ownership.
- Keep Matt Research output under `tmp/.research/`. Before delegation, the
  caller applies a value gate; when delegation is worthwhile, it uses
  `/internal-subagent-contract` and retains routing, authority, acceptance, and
  validation.
- Do not add Git-autonomy, Wayfinder workspace, Wayfinder critical-validation,
  Wayfinder grilling, or `grill-me` guided-question contracts to Matt imports.
- After composition, apply one marker-based scope-and-convergence guardrail to
  canonical `grill-me`; preserve the imported body, rounds, frontier,
  formatting, and invocation policy.
- Do not create or register new Git replay patches for imported-skill
  customizations. Keep existing legacy entries supported without extending
  their scope; incompatible legacy replay still stops for review.
- Append instruction overrides at the end of the affected `SKILL.md` in one
  marked note that explicitly supersedes earlier conflicting information.
  Preserve unrelated upstream content and replace the note idempotently.
- For path changes, search only the declared target bundle and rewrite matched
  path boundaries in text files, including executable scripts. Do not match
  surrounding prose, line numbers, or a full-file hash. Record the target,
  search rule, destination, and behavioral validation here and implement it
  in the candidate normalizer for every refresh.
- If the upstream path or producer changes beyond the recorded rule, inspect
  the new producer and update the bounded search and behavioral check. Do not
  silently assume that the old rule proves the new producer's destination.

## Matt Pocock Local Issue Tracker Paths

- Target only the `mattpocock-skills` source's canonical
  `mattpocock-setup-matt-pocock-skills`, `mattpocock-ask-matt`,
  `mattpocock-to-tickets`, `mattpocock-to-spec`, and `mattpocock-code-review`
  bundles, plus Setup's `issue-tracker-local.md`.
- Search every UTF-8 text file in those bundles, including nested references
  and executable scripts. Replace project-root `.scratch/` and `tracker/`,
  optionally prefixed by `./`, with `.issues/`, preserving suffixes and
  neighboring text. Do not rewrite canonical `tmp/.issues/` to a durable home.
  The match must not follow a letter, digit, underscore, dot,
  slash, or hyphen. Preserve nested paths, archive names, and bare directory
  names.
- After that rewrite, move exact root `.issues/<scope>/<feature>/spec.md`
  references, including legacy `tmp/.issues/` spec paths, to `.specs/` with
  their relative scope preserved. Match zero to two Area/Topic segments plus
  the feature, including placeholders. Preserve filename suffixes such as
  `.backup`. Rewrite `.issues/<scope>/<feature>/issues/` to
  `tmp/.issues/<scope>/<feature>/`, including the old temporary variant.
  Leave incoming issue paths without that ticket leaf unchanged.
  Preserve `## Wayfinding operations` sections in skill files byte-for-byte.
  In Setup's `issue-tracker-local.md`, preserve the workflow text but normalize
  Map, Child ticket and Frontier paths to root `tmp/.wayfinder/<effort>/`;
  leave the rest of that guide unchanged. Apply this helper-only rule on every
  refresh and keep it idempotent.
  This updates source defaults, not user records or consumer configuration.
- Apply this idempotent path rule through `normalize_candidate` on every
  refresh. Do not add a replay patch or override-registry entry.
- Append or replace one trailing `local-sync:spec-tracker-paths` note in the
  Setup, Ask Matt, To Tickets, and Code Review `SKILL.md` files. Incorporate the same path contract into To Spec's
  existing testing-decisions note rather than creating a second override.
- Setup's `issue-tracker-local.md` is a consumer guide, not another skill
  override. Normalize its introductory section, `Conventions`, and its single
  `When a skill says "publish to the issue tracker"` section structurally,
  independent of upstream prose, and remove any obsolete path override note.
  Fail explicitly before writing that file when the title or publication
  section or conventions section is missing or ambiguous. Preserve fetch and
  unrelated sections. In its Wayfinding section, preserve workflow text while
  normalizing only Map, Child ticket and Frontier paths to `tmp/.wayfinder/`.
  The three owned sections state the current layout-selection and tracker
  contract.
- Resolve explicit paths and tracker configuration first, only for the
  artifacts they govern. Select layout adoption from root `AGENTS.local.md` if
  present, otherwise root `AGENTS.md`. Only the exact line
  `Knowledge layout: internal-v2-knowledge` declares adoption. A mention without
  that line means not adopted.
  For an adopted layout, use the repository's placement reference or
  `internal-v2-knowledge`'s **Artifact placement** section. Do not copy its
  scoped paths into the generated Matt Pocock helpers.
- Without adoption or a configured tracker, inject the local defaults
  `.specs/<feature>/spec.md`, `.issues/<slug>.md`, and
  `tmp/.issues/<feature>/<NN>-<slug>.md`. Include declared Area and Topic
  before the feature for specs and tickets when applicable. Link temporary
  tickets to their approved durable source. Preserve existing records.
- Run `tests/scripts/test_candidate.py -k 'tracker_paths or spec_tracker_contract or local_tracker_template or to_spec_testing'`
  for legacy path rewrites, the injected layout contract, preserved neighboring
  content, publication parity, fail-closed template shape checks, stale-note
  replacement and idempotence; then run the full native sync suite. These
  tests establish transformation and projection parity, not model behavior.

## To Spec Testing Decisions Override

- Target only `mattpocock-skills` / canonical `mattpocock-to-spec` / `SKILL.md`.
- Append or replace the trailing `local-sync:to-spec-testing-decisions` marked
  note. Its path section carries the shared local spec/tracker contract above;
  its testing section overrides upstream seam confirmation and applies to
  `Testing Decisions`.
- Keep accepted mandatory checks separate from optional evaluations and
  proposed seams. Behavioral evaluation is optional unless explicitly required;
  missing optional runtime does not block publication or planning.
- Required evaluation prerequisites must be evidenced or recorded as unresolved.
  Do not invent a runner, waive a mandatory check, or conceal unresolved
  prerequisites behind `ready-for-agent`. Unperformed evaluation is `not-run`.
- Preserve unrelated upstream content and neighboring bundles. Verify fresh
  injection, stale-note replacement, and idempotence with
  `tests/scripts/test_candidate.py -k to_spec_testing`.

## Matt Pocock Domain Knowledge Compatibility

- Target only `mattpocock-skills` and the four files below. Preserve invocation
  policy, the source pin, neighboring bundles, and other bundle resources.
- In `mattpocock-grill-with-docs/SKILL.md`, preserve normalized frontmatter and
  replace the upstream dispatch body with the local workflow: use `/grill-me`
  for the interview, then use the `mattpocock-to-spec`,
  `mattpocock-to-tickets`, or `mattpocock-domain-modeling` skill directly for
  specifications, implementation tickets, glossaries and decisions. When a
  callable skill interface is unavailable, read the named skill file directly.
  Require approval for the proposed batch and omit a separate checkpoint.
- In `mattpocock-domain-modeling/SKILL.md`, remove context-local `docs/adr/`
  tree leaves adjacent to a same-indent `GLOSSARY.md` leaf, preserving the
  glossary and the central `docs/adr/` example. Match paths and tree delimiters,
  not explanatory prose or line numbers. Append or replace the
  `local-sync:domain-knowledge` note at the end.
- In `mattpocock-domain-modeling/ADR-FORMAT.md`, append or replace the trailing
  ADR note with the same placement rule and the local format precedence.
- In `mattpocock-setup-matt-pocock-skills/domain.md`, append or replace one
  trailing `local-sync:domain-reader` section. It applies only to an adopted
  layout: explicit read paths come first, then the maps from `docs/README.md`
  and the **Artifact placement** contract. Keep the upstream read paths
  unchanged for repositories without adoption.
- Both domain-modeling notes share the artifact placement rule with the tracker notes.
  Without a declared knowledge layout, keep existing glossary map links or
  glossary homes and use root `GLOSSARY.md` and `docs/adr/` as defaults.
  Preserve existing decision bodies and numbers and use the numbering sequence
  in the resolved directory. New documents have no managed-region markers.
  Require approval for the proposed batch and preserve existing content,
  customizations and incomplete placeholders.
- Run `tests/scripts/test_candidate.py -k 'restores_grill_with_docs_workflow or self_contained_interview or restores_domain_knowledge_contracts or domain_reader'`
  for fresh upstream restoration, stale-note replacement, publication parity,
  preserved neighboring content and invocation policy, and repeat-run
  stability. Then run the full native sync suite. These tests establish
  transformation behavior, not an agent's scope selection or consent
  compliance; those model scenarios remain `not-run`.

## Idea Refine Output Override

- Target only the canonical `addyosmani-idea-refine` bundle.
- Search every UTF-8 text file, including scripts and nested references, for
  the project-root path `docs/ideas` or `./docs/ideas`, and replace it with
  `tmp/ideas`. Preserve suffixes, unrelated text, paths such as
  `docs/ideas-archive`, and nested paths such as `other/docs/ideas`.
- Append or move one `local-sync:idea-refine-workspace` marked override to the
  end of `SKILL.md`. It keeps every idea artifact inside `tmp/ideas/` and
  retains user confirmation before saving the final one-pager.
- No replay patch or expected full-file hash owns this override. The native
  candidate tests execute the initialized script after normalization, check
  repeated runs and retained artifacts, simulate changed upstream wording and
  variable names, and verify scope and idempotence.
- Run `tests/scripts/test_candidate.py -k idea_refine` and the full native sync
  test suite before accepting changes to this rule. Keep test workspaces under
  repository-local `tmp/`.

## Single Implementation Plan

- Target only `addyosmani-planning-and-task-breakdown`. In every UTF-8 text
  file, replace project-root `tasks/plan.md` and `tasks/todo.md` (optionally
  prefixed by `./`) with `tmp/.plans/YYYY-MM-DD-HHMM-<topic>.md`. Preserve
  nested paths and filename suffixes such as `.backup`.
- Append one `local-sync:planning-output` override at the end of `SKILL.md`.
  It supersedes separate todo files, implicit tracker selection, creation of
  `tasks/`, and routine human checkpoint prompts. It requires one plan with
  detailed task contracts and a separate mutable progress section.
- The user's executor invocation authorizes the identified plan; a writer
  result or internal call does not. Explicit human gates and real blockers
  remain authoritative. Never overwrite other incomplete work or migrate plans.
- New implementation plans always stay under `tmp/.plans/`, including an
  explicitly requested alternative filename or tracker-backed plan.
- Test bounded path replacement, nested-path preservation, unchanged neighbors,
  upstream text additions, trailing override placement, and idempotence through
  `tests/scripts/test_candidate.py -k planning_normalization`.

## Retired Plan Skills And Gateway Routing

- `superpowers-writing-plans` and `superpowers-executing-plans` are retired:
  remove their manifest declarations and local bundles. Do not reimport them.
- Only in `superpowers-brainstorming`, replace complete `writing-plans` or
  `superpowers-writing-plans` names with `internal-gateway-writing-plans`.
  Only in `superpowers-subagent-driven-development`, replace `executing-plans`
  or `superpowers-executing-plans` with `internal-gateway-execute-plans`.
  Search all UTF-8 text resources in each declared target bundle. Preserve
  compound identifiers and unrelated content.
- Append one `local-sync:plan-gateway-routing` note after other normalizations.
  It overrides conflicting handoff instructions without adopting another
  workflow. Spec approval alone does not request a plan. Inline routing never
  manufactures the user's execution approval or widens writable authority.
- Preserve the legacy brainstorming description patch. Since normalization
  runs before replay and changes the verified content, recompute that existing
  override's `expected_content_hash` when its normalized output changes; do
  not add or extend a replay patch.
- Run `tests/scripts/test_candidate.py -k retired_planner_routing`, manifest
  tests, and the full native sync suite. Source snapshot path attestations must
  be rebuilt when the declared Superpowers import set changes; the pinned SHA
  does not change. Do not accept a stale attestation by weakening checks.
