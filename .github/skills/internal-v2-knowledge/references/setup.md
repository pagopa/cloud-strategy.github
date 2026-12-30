# Setup and verification

Inventory before proposing adoption. Keep code, tests, native configuration
and tracker items in their original homes.

1. Run `knowledge inventory --root <repo>` to write
   `tmp/knowledge-inventory.tsv`. Use `--exclude-root <path>` for known
   non-knowledge trees. Show the exclusions and file counts. The inventory
   lists Markdown, text, PDF and Office files and counts other files by folder.
   Rerun it to retain decisions for unchanged files and flag changed files.
2. Give each document one outcome: `move`, `leave`, `merge`, `delete` or
   `undecided`. Record it with `knowledge inventory --decide <outcome>
   --reason "<reason>" <path>... --root <repo>`. Add `--destination <path>` for
   `move` and `merge`, one path at a time. The command records a decision and
   does not carry it out. Setup leaves existing documents where they are:
   propose `leave` unless the user asked for a migration. A merge is a separately
   approved editorial change, not a `move` option.
   For a legacy `docs/domains/<domain>/projects/` folder,
   [choose the scope](../SKILL.md#choose-the-scope) of each entry: work that
   ends becomes a spec, and a stable part becomes a subdomain. Do not rename
   the folder as a whole.
3. Show one [proposal](#proposal) and wait for approval. No scaffold,
   migrations or configuration changes before it.
4. After approval, carry out the whole batch without asking again: add the
   adoption line and the links, install the kit, create the scopes, and apply
   move and deletion plans individually. Stop and ask only if a file changed
   after the preview or a conflict appears. `move` also updates the recorded
   hashes in the default inventory for the links it corrects; the plan lists
   that file. It never changes an outcome. After any other edit, rerun
   `inventory` and decide new and changed rows again. Do not change the root
   policy outside that batch.
5. Run `knowledge check --root <repo> --inventory` with the same exclusions,
   then the [kit checks](#standalone-kit). Report decided and applied counts
   separately. A new, changed, undecided, or unapplied row, or a
   `missing-scaffold` warning, makes setup partial; exit 1 is not success.

## Proposal

Write the proposal in this order, so the user sees a gap before approving it:

1. Anything you leave out of what the user asked for, with the reason. If
   nothing is left out, say that.
2. The files the user will see, by scope: `docs/`, `docs/domains/default/`, and
   each domain or subdomain the user named, all with the complete scaffold.
   For each domain, name its `.graphifyignore` too.
3. Changes outside `docs/`: adoption line, repository README link, the root
   [exclusions](#obsidian-and-exclusions), and the
   [hook and CI step](#checks-and-hooks).
4. The outcomes for existing documents, with exact paths and link repairs.
5. Other domains that the repository suggests, as candidates only. Do not
   create them without approval.
6. The installation digest, and one question that covers the whole batch.

## Standalone kit

Use the complete kit for setup even if a component is not needed today.
A request only to check, consult, or place does not authorize setup. Include
the following files and link changes in the proposal before writing:

- Install the tool and manifest in `docs/.knowledge/` using the approved
  digest. Keep the [Obsidian settings and root
  exclusions](#obsidian-and-exclusions) and the
  [hook configuration](#checks-and-hooks) under their stated conditions. Do not install Obsidian or Graphify or activate Git hooks.
- Copy [the guide](../assets/standalone/knowledge-guide.md) to
  `docs/knowledge-guide.md` and [the shared templates](../assets/standalone/knowledge-templates.md)
  to `docs/knowledge-templates.md`. Link the guide from `docs/README.md` and
  point any placement reference in the repository's adoption policy to the
  guide's **Artifact placement** section rather than to the source skill.
  If a target exists and differs, show the difference and ask before replacing
  it. If the kit is current, leave it unchanged.
- Always create `docs/domains/default/`, even when the user names other
  domains, and link it from the map in `docs/README.md`. Use it for work whose
  domain is unclear. Keep it when real domains are added.
- In every approved scope, including `default`, add missing `NOW.md`, `GLOSSARY.md`, and
  `architecture.md`. Link them from the scope map. Initialize `NOW.md` with
  `status: idle` and say there is no active handoff unless real active work is
  known. Mark glossaries or architecture that have no evidence as not yet
  documented. Do not overwrite any existing document.
- In every approved domain, including `default`, copy
  [`graphifyignore`](../assets/graphifyignore) to
  `docs/domains/<domain>/.graphifyignore`, even when no graph is planned: it
  keeps generated, archived and private content out of any later graph. A
  subdomain uses the file of its domain. If the file exists, keep it and show
  the missing patterns.
- Prepare `adr/`, `guides/`, `specs/`, `issues/`, `sources/`, `generated/`, and
  `archive/` in each scope. Use a `.gitkeep` in an empty collection so Git
  preserves it. Keep the shared templates available. Do not create sample
  decisions, issues, specs, source records, or generated output.

Check both kit documents and their links. `check` warns with `missing-scaffold`
for each scope that lacks a file or a collection, and for a missing `default`.
Verify that the guide's commands use only the installed tool. Run the installed
`check` and a read-only `place` from an isolated copy with no source skill.
Report that check and the original's version comparison separately. If a
component or proof is missing, name it; a clean inventory alone does not
establish a complete setup.

## Install or update

Run `knowledge install --root <repo>` from the original skill to preview
copying the tool and manifest to `docs/.knowledge/`. Review obsolete files
and get approval for the plan. Repeat with `--apply --expect <digest>` only
after approval. Update only on request. If interrupted, use `install --resume`
or `install --rollback` as described in
[transactions](move-and-delete.md#transactions).

Use the original to verify the installed bytes with `check`. A standalone
copy can detect accidental changes against its manifest, but it must report
the version as unverifiable without the original.

## Obsidian and exclusions

Obsidian is a human interface, not a requirement for the tool. Use `docs/` as
the vault and share only `docs/.obsidian/app.json`. Use
[`obsidian-app.json`](../assets/obsidian-app.json) as the proposed configuration.
Keep local preferences and other `.obsidian/` files out of git. Use relative
Markdown links, not wikilinks. Do not run or depend on the Obsidian CLI.

Keep the installed tool, private recovery data, trash and graph output out of
knowledge search, inventory and vault navigation. Keep `graphify-out/` ignored
at every depth. If the repository has a code graph, exclude `/docs/domains/`
from its root input; see [graphs](graphs.md) for the domain graph.

## Checks and hooks

Full `check` reports broken links and anchors to or from `docs/`, missing
scope README files, nested subdomains, legacy root `domains/`, legacy
`projects/` inside a domain and altered tool copies as errors. It reports
stale notes, missing archive replacements, provenance and disconnected notes as
warnings. It also warns about documents older than the sources they cite and
`NOW.md` files more than 30 days old unless explicitly marked `status: idle`.
It warns with `status-mismatch` when a scope README and its `NOW.md` contradict
each other (`active` and `idle`). Once the tool is installed, it warns with
`missing-scaffold` for each incomplete scope and lists the missing names.
Report where each date comes from (`last_verified`, Git or file time) and how
reliable it is.

`check --pre-commit` compares staged content with HEAD and blocks only
introduced errors, including inbound links to moved or deleted files. Warnings
and unchanged errors do not block. An unrelated commit reports that nothing
needed checking.

If the repository already uses pre-commit, include this local hook in the
proposal. The guard keeps commits working where the tool is not installed:

```yaml
- repo: local
  hooks:
    - id: knowledge-check
      name: Knowledge check
      entry: >-
        sh -c 'test ! -f docs/.knowledge/knowledge.py ||
        exec python3 docs/.knowledge/knowledge.py check --root . --pre-commit'
      language: system
      pass_filenames: false
      always_run: true
```

- If CI runs pre-commit on all files, nothing is staged and the hook checks
  nothing. Propose `SKIP=knowledge-check` for that run and a separate step that
  runs `python3 docs/.knowledge/knowledge.py check --root .` with Python 3.13 or
  newer, only when the tool is installed.
- If another repository syncs the pre-commit or CI file here, propose the
  change in that source repository. A local edit would be overwritten.
- If the repository does not use pre-commit, add neither the hook nor a CI step.
- Say whether the hook runs on local commits. A declared hook is not an active
  one: look for a Git hook that calls pre-commit. `pre-commit install` refuses
  to run when `core.hooksPath` is set.
