---
name: internal-v2-knowledge
description: "Use when preparing or verifying repository knowledge structure, approving evidence-backed knowledge changes, or correcting and redistributing knowledge work units."
---

# Internal V2 Knowledge

Prepare and verify one repository knowledge vault. Keep reading independent of
this skill, apply writes only after explicit approval, and preserve evidence and
accepted decisions.

## When to use

- Prepare a repository that lacks or contradicts the agreed knowledge layout.
- Verify and reorder a disordered project or work unit.
- Propose capture, correction, replacement, removal, or redistribution of
  evidence-backed knowledge.
- Locate existing decisions, principles, lessons, sources, and work units.
- Resolve an artifact destination for a caller without writing files.

## When not to use

- Follow the repository's declared owner for knowledge maintenance outside
  this placement contract.
- Route Markdown-only wording or Mermaid-only changes to their owning skills.
- Route code, tests, generators, custom trackers, CI, or Graphify implementation
  to their native owners.
- Infer authority or migrate live work when the exact destination or responsible
  unit is unclear.

## Placement contract

- The repository root is the only vault and never a project.
- Every repository has at least one domain. `domains/` and `projects/` are scope
  boundaries; every project lives inside a domain.
- A domain with no projects is the work unit. It holds sources, analyses,
  specifications, issues, and active-state records.
- A domain with projects holds only its README, optional glossary, shared
  principles and lessons, and decisions in `docs/adr/`.
- Work content moves to projects only through an approved redistribution.
- Root files hold the map, `AGENTS.md`, cross-cutting decisions, shared files,
  and `tmp/`. Root `docs/` and domain content stay in the same vault tree.
- Root `AGENTS.md` defines reading order, "where things go" rules, and
  duplicate-name handling.
- Do not create a `knowledge/` wrapper. The repository root is the vault.
- Create `specs/` and `issues/` inside a work unit only when that unit uses local
  specifications or tickets.
- Keep code, tests, generators, custom trackers, and native configuration in
  their existing native locations.
- Use `README.md` in every scope. Use project status and domain-without-project
  status in `README.md` front matter. Use `NOW.md` in a work unit only while
  active.
- Create `PRINCIPLES.md` and `LESSONS.md` only for the first approved entry.
  Each principle links to a decision; each lesson links to evidence.
- Use `sources/`, `generated/`, `archive/`, `_template/`, and `docs/adr/` only
  for their specified purposes. Generated files name their generating script.
  Archive entries link to replacements. Collection items copy `_template/` and
  retain required fields.
- Cross-domain specifications and requests have one responsible-unit home.
  If ownership is unclear, ask before writing.

### Artifact placement

A caller provides the artifact type, feature or record slug where relevant,
and any known owner or source reference. Resolve explicit repository paths
and trackers first. Use the root, domain and project README maps to identify
the responsible unit. A project unit is `domains/<domain>/projects/<project>/`.
A domain without projects is its own unit at `domains/<domain>/`.

| Artifact | Destination |
| --- | --- |
| Specification | `<unit>/specs/<feature>/spec.md` |
| Incoming issue | `<unit>/issues/<slug>.md` |
| Implementation ticket for a project | `tmp/.issues/<domain>/projects/<project>/<feature>/<NN>-<slug>.md` |
| Implementation ticket for a domain without projects | `tmp/.issues/<domain>/<feature>/<NN>-<slug>.md` |
| Glossary | `GLOSSARY.md` at the responsible project, domain or root scope |
| ADR | `docs/adr/<NNNN>-<slug>.md` at the responsible project, domain or root scope |

Use the root scope for repository-wide terms and cross-cutting decisions. Honor
the existing numbering and filename convention in the resolved ADR directory.
Number new implementation tickets from `01` per feature and link them to their
durable source. Resolve requests across domains to one responsible unit.

Return the destination relative to the repository root, or the configured
remote tracker, and the evidence for the owner. Ask if ownership is ambiguous.
Resolution is read-only. The caller handles content, publication and approvals.

## Prepare

1. Detect the existing root, domains, work units, README files, and exclusions.
2. Propose the root map, root `AGENTS.md`, at least one domain, work-unit README
   files, and applicable Obsidian and Graphify exclusions.
3. Include the exact paths and evidence for every proposed change. In the
   root layout declaration, link to the readable **Artifact placement**
   contract. Use `AGENTS.local.md` for the declaration when that file exists,
   otherwise use `AGENTS.md`.
4. Propose `PRINCIPLES.md` or `LESSONS.md` only for an approved first entry.
5. Apply only the explicitly approved batch. If no approval is given, stop.

Repeating preparation with unchanged inputs produces no proposal or write.
Preparation, verification, and daily knowledge work use natural language.
They have no special command vocabulary.

## Verify and reorder

Verification is read-only. Check broken links, missing README files,
references to nonexistent folders, duplicate project names, active and closed
`NOW.md` placement, generated and archive placement, collection fields,
`last_verified`, principles, lessons, and empty optional files.

Return defects with exact locations, then propose a redistribution or
reorganization plan. Read current sources before copies or graphs. Do not write,
move, or repair in verification mode.
For every defect, report the exact path, observed evidence, impact, and the
smallest proposed correction. Keep the proposal read-only until approval.

Ask before opening a duplicate project name. Mark an existing duplicate in the
domain map with `⚠ also in: <domain>`. Do not load sibling projects unless the
question requires them.

## Human approval and daily work

Before capture, correction, removal, or redistribution, show the exact claim or
text, evidence, destination, and all affected links in chat.

Wait for explicit approval of that batch. Apply only approved content. Silence
or refusal leaves no file, queue, note, log, or hidden checkpoint.

Keep reasoning, provenance, source dates, methods, and complete analysis
documents. Label facts, assumptions, proposals, accepted decisions, and open
questions consistently. Link material claims and numbers to evidence.

Read the root map, then the domain map, then the work-unit README and `NOW.md`
if active. Follow links to existing principles, lessons, decisions, evidence,
and analyses. Current sources prevail over copies or stale graphs.

## Correction and removal

Distinguish a traceable replacement from a true deletion. A replacement keeps
the old record, names exactly what it replaces, and adds forward and backward
links. Accepted decision bodies and numbers never change.

A true deletion needs prior review of exact content and paths, affected
references, derived copies, and impact. It creates no archive copy. It
preserves protected sources and accepted decisions. Verify remaining links and
report detectable residues.

Stop if protected sources or unverifiable copies prevent defensible erasure.
Do not claim complete deletion without evidence.

After a manual deletion, report broken links, unsupported claims, and stale
graph evidence. Propose corrections; do not recreate deleted content or present
withdrawn facts as current.

## Obsidian and Graphify

Keep the vault at the repository root. Keep `.obsidian/` limited to technical
root configuration and never edit it manually. Use relative Markdown links.
Use this exclusion expression for search and graph:
`(^|/)(generated|archive|graphify-out|tmp)(/|$)`.
Create Bases only as optional views; they are not required.
Use aliases to qualify repeated names and avoid ambiguous human navigation.

One graph belongs to one work unit. Create it only from a manual Graphify run
inside that project or domain-without-project unit. Never create a root or
domain-wide graph.

Before every manual run:

1. Warn that note text will be sent to a language model.
2. Check the `.graphifyignore` for the work unit.
3. List or verify the effective files Graphify would select.
4. Stop before sending anything if generated, archive, graphify output, tmp,
   data, confidential, or other excluded content cannot be proven absent.

Never regenerate Graphify automatically or use Obsidian export. A missing or
stale graph never replaces maps and current files.

## Completion

Report changed paths, supporting evidence, defects found, remaining residues,
and the next approval or verification step. Do not report a write when there was
only silence or refusal.
