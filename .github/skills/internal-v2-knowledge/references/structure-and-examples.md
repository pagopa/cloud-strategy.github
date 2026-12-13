# Structure and examples

Use these examples to place repository knowledge without creating a parallel
vault or moving native software assets.

## Contents

- [Complete folder structures](#complete-folder-structures)
  - [Scenario A: single-domain workspace](#scenario-a-single-domain-workspace)
  - [Scenario B: multi-domain workspace](#scenario-b-multi-domain-workspace)
  - [Scenario C: software repository](#scenario-c-software-repository)
- [Fixed and free names](#fixed-and-free-names)
- [Copyable file examples](#copyable-file-examples)
  - [Root README](#root-readme)
  - [Root AGENTS](#root-agents)
  - [Domain-with-projects README](#domain-with-projects-readme)
  - [Work-unit README](#work-unit-readme)
  - [NOW](#now)
  - [Principles and lessons](#principles-and-lessons)
  - [Superseding ADR](#superseding-adr)
  - [Collection template and item](#collection-template-and-item)
  - [Generated and archived files](#generated-and-archived-files)
  - [Graphify ignore](#graphify-ignore)
- [Obsidian optional setup](#obsidian-optional-setup)

## Complete folder structures

The repository root is the only vault. It is never a project.

### Scenario A: single-domain workspace

Use this shape when a domain has no `projects/` directory. The domain is the
work unit.

```text
billing-platform/
├── README.md
├── AGENTS.md
├── PRINCIPLES.md
├── LESSONS.md
├── docs/
│   └── adr/
│       └── 0001-billing-ownership.md
├── tmp/
└── domains/
    └── billing-ops/
        ├── README.md
        ├── NOW.md
        ├── GLOSSARY.md
        ├── cost-review.md
        ├── sources/
        │   └── 2026-12-01-invoice-export.csv
        ├── specs/
        │   └── quarter-close/
        │       └── spec.md
        ├── issues/
        │   └── export-lag.md
        ├── docs/
        │   └── adr/
        │       └── 0001-retain-quarterly-export.md
        ├── generated/
        ├── archive/
        ├── .graphifyignore
        └── graphify-out/
            ├── graph.json
            ├── graph.html
            └── GRAPH_REPORT.md
```

`domains/billing-ops/` owns sources, analyses, specifications, issues, and
active-state records. `NOW.md` remains only because this work unit is active.
The root does not hold work content.

### Scenario B: multi-domain workspace

This domain has no projects. This other domain has shared knowledge and one
heavy project.

```text
cloud-strategy/
├── README.md
├── AGENTS.md
├── PRINCIPLES.md
├── LESSONS.md
├── projects.base
├── docs/
│   └── adr/
│       └── 0001-responsible-unit-home.md
├── tmp/
└── domains/
    ├── cloud-finops/
    │   ├── README.md
    │   ├── NOW.md
    │   ├── GLOSSARY.md
    │   ├── quarterly-review.md
    │   ├── sources/
    │   │   └── 2026-11-30-usage-ledger.csv
    │   ├── specs/
    │   │   └── reserved-capacity/
    │   │       └── spec.md
    │   ├── issues/
    │   │   └── forecast-drift.md
    │   ├── docs/
    │   │   └── adr/
    │   │       └── 0001-reserved-capacity-method.md
    │   ├── generated/
    │   ├── archive/
    │   ├── .graphifyignore
    │   └── graphify-out/
    │       ├── graph.json
    │       ├── graph.html
    │       └── GRAPH_REPORT.md
    └── platform-network/
        ├── README.md
        ├── GLOSSARY.md
        ├── PRINCIPLES.md
        ├── LESSONS.md
        ├── docs/
        │   └── adr/
        │       └── 0001-egress-ownership.md
        └── projects/
            └── egress-procurement/
                ├── README.md
                ├── NOW.md
                ├── GLOSSARY.md
                ├── offers/
                │   ├── _template/
                │   │   └── README.md
                │   ├── offers.base
                │   └── northern-link/
                │       ├── sheet.md
                │       └── data.toml
                ├── sources/
                │   └── 2026-12-05-northern-link.pdf
                ├── generated/
                │   └── scorecard.csv
                ├── archive/
                │   └── 2026-11-18-brief.md
                ├── docs/
                │   └── adr/
                │       └── 0001-peer-egress-review.md
                ├── .graphifyignore
                └── graphify-out/
                    ├── graph.json
                    ├── graph.html
                    └── GRAPH_REPORT.md
```

`domains/cloud-finops/` is a work unit because it has no `projects/` directory.
`domains/platform-network/` is navigation and shared knowledge. Its project
owns work content, a collection, sources, generated files, archive entries,
ADR decisions, and its own graph.

### Scenario C: software repository

Native repository paths remain in place. The `domains/` tree holds navigation
and work records only.

```text
gateway-service/
├── README.md
├── AGENTS.md
├── PRINCIPLES.md
├── LESSONS.md
├── src/
│   └── api/
├── tests/
│   └── api/
├── scripts/
│   └── build_scorecard.py
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   └── adr/
│       └── 0001-api-contract.md
├── tmp/
└── domains/
    └── platform-api/
        ├── README.md
        ├── GLOSSARY.md
        ├── PRINCIPLES.md
        ├── LESSONS.md
        ├── docs/
        │   └── adr/
        │       └── 0001-versioning.md
        └── projects/
            └── request-routing/
                ├── README.md
                ├── NOW.md
                ├── sources/
                │   └── 2026-12-01-routing-brief.md
                ├── specs/
                │   └── route-policy/
                │       └── spec.md
                ├── docs/
                │   └── adr/
                │       └── 0001-route-fallback.md
                ├── generated/
                │   └── route-coverage.md
                └── archive/
                    └── 2026-11-15-route-plan.md
```

Do not create a `knowledge/` wrapper, a third project level, or hidden
dot-folders for human content. Implementation tickets do not replace
durable specifications. Keep project knowledge in `domains/platform-api/`,
not in `src/`, `tests/`, `scripts/`, or `.github/`.

## Fixed and free names

Fixed names have a specified purpose. Free names describe project content and
must be introduced in the responsible README.

| Name | Status | Rule |
| --- | --- | --- |
| `sources/` | Fixed | Store original, dated inputs. Never edit or silently rewrite them. |
| `generated/` | Fixed | Store script output only. Name the generating script in the first line. Never edit by hand. |
| `archive/` | Fixed | Store superseded material. Add a link to the replacement. |
| `docs/adr/` | Fixed | Store one numbered decision record per accepted decision. |
| `_template/` | Fixed collection marker | Live only inside a collection folder. Define required fields and copy it to new items. |
| `specs/` | Fixed optional | Create inside a work unit only when it uses local specifications. |
| `issues/` | Fixed optional | Create inside a work unit only when it uses local tickets. |
| `README.md` | Required in every scope | Describe the scope, parent, and children or free content. |
| `NOW.md` | Conditional in work units | Keep only while `status: active`. Remove or move it when status changes. |
| `GLOSSARY.md` | Optional | Define terms at the responsible root, domain, or project scope. |
| `PRINCIPLES.md` | Optional | Create only at the first approved principle. Every principle links to a decision. |
| `LESSONS.md` | Optional | Create only at the first approved lesson. Every lesson links to dated evidence. |
| `AGENTS.md` | Root required; project optional | Root defines reading order and placement. Projects use it only for local rules. |
| `.graphifyignore` | Work-unit optional | Required before every manual Graphify run. |
| `graphify-out/` | Work-unit optional | Create only after a manual Graphify run. |

## Copyable file examples

These examples use relative links. They demonstrate a complete but minimal
record; they do not add setup markers or placeholders.

### Root README

```markdown
# Network and Cost Knowledge

This root is the repository map. It does not contain project work.

## Domains

- [Cloud FinOps](domains/cloud-finops/README.md)
- [Platform Network](domains/platform-network/README.md)

## Shared decisions

- [Responsible-unit rule](docs/adr/0001-responsible-unit-home.md)
```

### Root AGENTS

```markdown
# Repository agent rules

## Reading order

1. Read this file and [the root map](README.md).
2. Read the responsible domain map.
3. Read the work-unit README and active `NOW.md`.
4. Follow only linked decisions, evidence, and analyses.

## Where things go

Follow [Artifact placement](.github/skills/internal-v2-knowledge/SKILL.md#artifact-placement).

The root holds the map, cross-cutting decisions, shared terms, and `tmp/`.
Every project lives at `domains/<domain>/projects/<project>/`.
A domain with no `projects/` directory is the work unit.
Keep code, tests, scripts, custom trackers, and native configuration in place.

## Duplicate names

Ask before opening a project name that exists in more than one domain.
During verification, report missing `⚠ also in: <domain>` markers in domain
README files. Apply proposed markers only in a separately approved edit.
Do not load sibling projects unless the current question requires them.
```

The layout declaration must link to the readable Artifact placement contract.
Use `AGENTS.local.md` when it exists; otherwise use this root `AGENTS.md`.

### Domain-with-projects README

```markdown
# Platform Network

This domain owns navigation and shared knowledge. Project work stays below
`projects/`.

## Projects

| Project | Status |
| --- | --- |
| [Egress Procurement](projects/egress-procurement/README.md) | active |
| [Peering Review](projects/peering-review/README.md) | paused |

The [Landing Zone](projects/landing-zone/README.md) project is
`⚠ also in: platform-design`.

## Shared knowledge

- [Principles](PRINCIPLES.md)
- [Lessons](LESSONS.md)
- [Decisions](docs/adr/)

## Root knowledge

- [Root principles](../../PRINCIPLES.md)
- [Root lessons](../../LESSONS.md)
- [Root decisions](../../docs/adr/)
```

Every project table entry must be a link to an existing project README. Link
PRINCIPLES and LESSONS only when those files exist.

### Work-unit README

```markdown
---
status: active
type: vendor-analysis
aliases:
  - Cost Operations
last_verified: 2026-12-13
---

# Cloud FinOps

This domain is a work unit because it has no `projects/` directory.

## Current navigation

- [Resume point](NOW.md)
- [Quarterly cost source](sources/2026-11-30-usage-ledger.csv)
- [Cost review](quarterly-review.md)
- [Reserved capacity specification](specs/reserved-capacity/spec.md)
- [Open issue](issues/forecast-drift.md)

## Folder guide

- `sources/` contains dated original inputs.
- `quarterly-review.md` and other free-name files hold work content.
- `generated/` contains script output and is not edited by hand.
- `archive/` contains superseded material with replacement links.
- `specs/` and `issues/` exist because this work unit uses both.

## Ancestors

- [Domain principles](PRINCIPLES.md)
- [Domain lessons](LESSONS.md)
- [Domain decisions](docs/adr/)
- [Root principles](../../PRINCIPLES.md)
- [Root lessons](../../LESSONS.md)
- [Root decisions](../../docs/adr/)
```

Allowed status values are `active`, `paused`, and `closed`. `type`, `aliases`,
and `last_verified` are optional. The README links to existing ancestor files
without merging or indexing them.

### NOW

Keep NOW only in an active work unit.

```markdown
---
status: active
---

# NOW

**As of:** 2026-12-13

## In progress

- Reconcile the November usage ledger against the invoice export.

## Next step

- Approve the reserved-capacity method after the pricing review.

## Blockers

- The December export has not arrived.

## Links

- [Usage ledger](sources/2026-11-30-usage-ledger.csv)
- [Cost review](quarterly-review.md)
- [Reserved capacity ADR](docs/adr/0001-reserved-capacity-method.md)
```

### Principles and lessons

Create these files only for the first approved entry. Never leave them empty.

```markdown
# Principles

## Preserve the source boundary

Original inputs stay in `sources/` and may be cited but never silently edited.
This follows [ADR 0001](docs/adr/0001-source-boundary.md).
```

```markdown
# Lessons

## Verify monthly exports before analysis

The November reconciliation failed because the ledger omitted credit adjustments.
The dated evidence is in [the reconciliation](../../cloud-finops/sources/2026-12-13-reconciliation.md).
```

Each principle must link to the motivating ADR. Each lesson must link to
dated evidence.

### Superseding ADR

An accepted decision body and number never change. Keep the old record and
add one superseding record.

```markdown
# 0001: Require a second reviewer

## Status

Accepted

## Decision

The production change requires a second reviewer.

## Forward

Replaced in part by [ADR 0002](0002-limit-reviewer-exceptions.md).
That record replaces only the exact clause reproduced below.
```

```markdown
# 0002: Permit time-bounded review exceptions

## Status

Accepted

## Replaces

This record supersedes only this exact clause from
[ADR 0001](0001-require-a-second-reviewer.md):

> The production change requires a second reviewer.

The remaining accepted text in ADR 0001 stays valid.

## Decision

The production change requires a second reviewer, except during the declared
two-hour incident window.

## Backward

See [ADR 0001](0001-require-a-second-reviewer.md), which keeps the
unchanged clauses and links here.
```

The old body is unchanged. The quote names the one replaced clause exactly.

### Collection template and item

```markdown
---
required_fields:
  - vendor
  - quote_date
  - expiry_date
  - source
  - status
---

# Offer template

Copy this folder to a new item. Required fields are declared above.
```

The compliant collection item copies all required front matter keys:

```markdown
---
vendor: Northern Link
quote_date: 2026-12-05
expiry_date: 2027-01-31
source: ../sources/2026-12-05-northern-link.pdf
status: active
---

# Northern Link

The recorded quote is [linked to its source](../sources/2026-12-05-northern-link.pdf).
```

### Generated and archived files

Start generated Markdown with the generating script.

```markdown
<!-- Generated by scripts/build_scorecard.py -->

# Route Coverage

This file is generated output. Change the inputs and rerun
`scripts/build_scorecard.py`; never edit this file by hand.
```

The archive record points to the active replacement.

```markdown
# 2026-11-15 Route Plan

This record is superseded.

Replacement: [Current route policy](../specs/route-policy/spec.md).
```

Generated files and archive records belong in their fixed folders. Neither is
current evidence by its own position.

### Graphify ignore

Use this work-unit `.graphifyignore`:

```text
/generated/
/archive/
/graphify-out/
/tmp/
/data/
/vendor-offers/
/confidential/
```

Verify the effective syntax in the installed Graphify version before use.

## Obsidian optional setup

The following setup is optional and illustrative. The repository layout must
work without Obsidian.

- Set the vault to the repository root only.
- Keep `.obsidian/` limited to app-managed technical configuration.
- Never edit `.obsidian/` manually.
- Use relative Markdown links for cross-tool portability.
- Avoid `[[wikilinks]]` in durable knowledge files.
- Use `aliases` in front matter to qualify duplicate human names.
- Keep Graphify graphs local to a project or a domain without projects.

Enter this exact expression in Obsidian Settings under **Excluded files**:

```text
(^|/)(generated|archive|graphify-out|tmp)(/|$)
```

An illustrative root `projects.base` view can filter project front matter:

```yaml
filters:
  and:
    - file.inFolder("domains")
    - file.hasTag("project")
views:
  - type: table
    name: Projects
    order:
      - file.name
      - status
      - aliases
```

A collection `offers.base` can live beside a collection item:

```yaml
filters:
  and:
    - file.inFolder("domains/platform-network/projects/egress-procurement/offers")
    - file.hasProperty("vendor")
    - file.hasProperty("expiry_date")
views:
  - type: table
    name: Offers
    order:
      - vendor
      - quote_date
      - expiry_date
      - status
```

Bases are views, not source files or required folders.
