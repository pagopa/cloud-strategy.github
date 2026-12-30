# Setup and verification

Inventory before proposing adoption. Keep code, tests, native configuration
and tracker items in their original homes.

1. Run `knowledge inventory --root <repo>` to write
   `tmp/knowledge-inventory.tsv`. Use `--exclude-root <path>` for known
   non-knowledge trees. Show the exclusions and file counts. The inventory
   lists Markdown, text, PDF and Office files and counts other files by folder.
   Rerun it to retain decisions for unchanged files and flag changed files.
2. Fill the five columns (`path`, `sha256`, `outcome`, `destination`, `reason`)
   with one disposition per document: move, leave, merge, delete, or
   undecided. Use the accepted TSV values `move`, `leave`, `merge`, `delete`,
   `undecided`. Present exact paths, exclusions, issues and link repairs.
   A merge is a separately approved editorial change, not a `move` option.
   No placeholders, migrations or configuration changes before approval.
   For a legacy `docs/domains/<domain>/projects/` folder,
   [choose the scope](../SKILL.md#choose-the-scope) of each entry: work that
   ends becomes a spec, and a stable part becomes a subdomain. Do not rename
   the folder as a whole.
3. In the approved batch, add the adoption line to the applicable policy,
   add the map and only approved real documents, and apply move/deletion plans
   individually. `move` also updates the recorded hashes in the default
   inventory for the links it corrects; the plan lists that file. It never
   changes a disposition. After any other edit, rerun `inventory` and decide
   the changed rows again. Do not change the root policy outside that batch.
4. Run `knowledge check --root <repo> --inventory` with the same exclusions.
   Report decided and applied counts separately. A new, changed, undecided, or
   unapplied row makes setup partial; exit 1 is not success.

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
`NOW.md` files idle for over 30 days.
Report where each date comes from (`last_verified`, Git or file time) and how
reliable it is.

Only if the repository already uses pre-commit, propose a local hook running
`python3 docs/.knowledge/knowledge.py check --pre-commit`. Add it only after
approval; do not add a CI workflow. This mode compares staged content with
HEAD and blocks only introduced errors, including inbound links to moved or
deleted files. Warnings and unchanged errors do not block. An unrelated
commit reports that nothing needed checking.
