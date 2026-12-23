---
name: local-agent-sync-install-ai-resources
description: Use when repository skills are missing from the home installation, or when planning, auditing, or applying repository-owned AI resources and the portable AGENTS.md baseline to home runtimes.
---

# Local Agent Sync Home AI Resources

Produce a compact report of a `plan`, `audit`, `doctor`, `sync`, or `apply` run
that projects repository-owned AI resources to the home runtimes. This skill is
the operating engine for `.github/agents/local-sync-install-ai-resources.agent.md`.

The repository is the only source of truth for managed resources. Home is a
runtime projection: a write through a managed skill link writes the repository
bundle directly.

## When to use

- Repository skills are missing or stale in the home installation.
- Repository-owned skills, agents, or the portable `AGENTS.md` baseline must be
  planned, audited, or applied to home runtimes.

## Destination Before Mode

Distinguish installation drift from upstream catalog drift before selecting a mode.

- **Home:** use this workflow when repository bundles exist but their home links
  are absent or stale.
- **Upstream:** route declared external-source refreshes into the repository to
  /local-agent-sync-external-resources. Do not install home links instead.
- **Unclear:** ask whether the missing resource is in the repository or the home
  installation before fetching or writing. Naming an external-sync skill does
  not establish the destination.

## Rules for every run

- **Authorization:** do not run a real-home command unless the user requested a
  home change. Inspection or a routing recommendation does not authorize
  real-home mutation. Use a temporary home for tests and acceptance checks.
- **Direction:** reverse synchronization, reconciliation, and copied-skill
  fallback are forbidden.
- **Real directories:** keep `~/.agents/skills/`, `~/.copilot/agents/`, and
  `~/.codex/agents/` real directories. Never replace one of these roots with a
  link.
- **Local policy:** `AGENTS.local.md` is an optional repository-only layer. Never
  synchronize it.

## Workflow

Fix the destination, then the targets, then the mode.

1. Resolve the destination with the section above.
2. Choose the targets from the request:

   | Request | Command |
   | --- | --- |
   | `.agents` as a whole: refresh all repository-managed resources under `~/.agents/` | `sync --targets skills,agents.md` |
   | Only `agents.md`, the global `AGENTS.md` baseline | `sync --targets agents.md` |
   | Only skills, or the default repository-to-home sync | `sync --targets skills` |
   | Skills and native runtime agents | `sync --targets skills,copilot,codex,opencode` |

   Accept `agents-md` as a CLI alias for `agents.md`. If step 3 selects another
   mode, keep the `--targets` value and replace `sync`.
3. Choose the mode. If runtime support decides the mode, read
   [`references/runtime-support-matrix.yaml`](references/runtime-support-matrix.yaml)
   first.

   | Mode | Use | Effect |
   | --- | --- | --- |
   | `plan --targets skills` | Dry review; `dry-run` is an alias | Does not modify managed resources |
   | `audit --targets skills` | Drift inspection | Does not modify managed resources |
   | `doctor --targets skills` | Readiness check of roots, support, catalog sources, and state | Does not modify managed resources |
   | `sync --targets skills` | A requested home change | May auto-apply clean work, including `agents.md`. Stops for blockers, missing-directory approval, or copied-agent prune gates. |
   | `apply --targets skills` | Explicit materialization | Needs an explicit request |

   `--create-missing-dirs` and `--prune-managed` also need an explicit request.
   `plan`, `audit`, and `doctor` persist a snapshot and lock under the home sync
   state root, so they are not free of filesystem writes.
4. Run the command with this bundle's `scripts/run.sh`, from a folder inside this
   repository. It needs no manual environment setup: it creates a skill-local `.venv` under `scripts/` and installs
   `requirements.txt` with `pip --require-hashes`, again only when the recorded
   hash changes. `PYTHON_BIN` overrides the default `python3`.
   `./.github/tools/run.sh sync_home_ai_resources ...` is a delegating
   compatibility entrypoint.
5. If a blocker or remediation is relevant, read
   [`references/error-codes.md`](references/error-codes.md) and translate each
   code into a plain-language next action.
6. After `sync` or `apply`, run `audit` with the same `--targets` value and report
   any drift or blocker.
7. Report linked resources, unlinked resources, copied agents, unchanged
   resources, and blockers. Do not list all unchanged skills. Use
   `--format compact` for automation.

## What each resource becomes

For manifest, planning, path safety, and verification details, read
[`references/sync-contract.md`](references/sync-contract.md).

| Repository source | Home projection |
| --- | --- |
| Eligible skill bundles | Only one canonical absolute link each, under `~/.agents/skills/` |
| Root `AGENTS.md`, the only source | Managed copy at `~/.agents/AGENTS.md`. Adopt and overwrite an unmanaged target file. |
| `.github/agents/*.agent.md`, except names that start with `local-` | Copilot: canonical absolute link. Codex and OpenCode copy targets only: translated copy. |
| `.codex/agents/*.toml` | Codex only: canonical absolute link to `.codex/agents/` |
| `.opencode/agents/*.md` | OpenCode only: canonical absolute link to `.opencode/agents/` |

Agent files are discovered automatically.

| State found in home | Result |
| --- | --- |
| Directory with an eligible repository skill ID | Removed without backup and replaced by the link |
| Unmanaged link that already matches | Adopted into the manifest without replacement |
| Broken link, or link to another checkout | Blocks the operation |
| Manifest-managed, unchanged agent copy | Migrated to its canonical link |
| Unmanaged or locally modified agent copy | Blocks the operation |
| Stale manifest-v2 managed link | Unlinked automatically |
| Stale copied agent | Kept until explicit `--prune-managed` |
| Home-only skill, including catalog-excluded `graphify` and every `local-*` bundle | Unmanaged and preserved |
| No symlink support | Blocks the operation. Never copy a skill as a fallback. |

- If a repository skill is renamed, rerun `sync --targets skills`: it removes the
  stale managed link and creates the link for the new skill ID.
- If the repository checkout moves, the old links block `sync` with
  `link-target-missing` or `link-target-mismatch`. List them and ask for approval.
  Then remove only those links, never their targets, and rerun `sync` so links
  point to the new canonical source paths.

## Validation

After changing this bundle, run:

- The focused tests under
  `.github/skills/local-agent-sync-install-ai-resources/tests/scripts`.
- `bash -n <file>` for `scripts/run.sh` and `.github/tools/run.sh`, one file per
  call, if a shell entrypoint changed.
- `./.github/tools/run.sh build-inventory --root .`, to rebuild
  `.github/INVENTORY.md` after bundle changes.
- `./.github/tools/run.sh validate-catalog --root . --include-token-risks`, after
  bundle or automation changes.

Read [`references/home-sync-catalog.yaml`](references/home-sync-catalog.yaml) only
when changing discovery policy or explicit agent resources.
