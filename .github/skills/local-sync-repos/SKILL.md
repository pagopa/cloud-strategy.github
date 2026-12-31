---
name: local-sync-repos
description: Use when aligning a consumer repository to this repository's managed instruction, root-policy, shared-hygiene, and workspace Copilot approval baseline while preserving target local-* assets.
---

# Local Sync Repos

Produce a reviewed `plan`, or an explicitly requested `apply`, that aligns one
consumer repository with this repository's managed baseline and preserves its
`local-*` files. This skill is the mandatory operating engine for
`.github/agents/local-sync-repos.agent.md`.

## When to use

Use this skill to align a consumer repository with the managed instruction,
root-policy, shared-hygiene, and workspace Copilot approval baseline.

## When not to use

- Do not synchronize agents, skills, prompts, inventory, documentation, lesson
  ledgers, or unrelated workflows.
- Do not synchronize `.pre-commit-config.yaml` or
  `.github/workflows/_pre-commit.yml`. Each repository owns its own copy,
  because the hooks depend on the technologies that it uses.
- **Home installation:** route to /local-agent-sync-install-ai-resources.
- **Declared upstream refresh:** route to /local-agent-sync-external-resources.

## Managed paths

Manage only these exact target paths.

Mirror these files exactly from the source:

- `AGENTS.md`
- `.python-version`
- `.editorconfig`
- `.vscode/settings.json`
- `.github/copilot-instructions.md`
- `.github/workflows/_pr-title.yml`

Handle these paths differently:

- `.github/instructions/**`: mirror the source. Keep target
  `.github/instructions/**/local-*` files byte-identical. Delete other
  target-only instruction files only during an explicitly requested `apply`.
- `AGENTS.local.md`: if missing, create it once, header-only, from the template.
  Never overwrite or delete an existing copy.

## Rules for every run

- **Default mode:** run `plan` unless the user explicitly requests `apply`.
- **User decisions:** when this workflow needs a user decision, ask one explicit
  question and stop. Do not invent a default, continue, edit files, or run
  commands until the user replies.
- **History:** do not include commit or push steps; repository history remains
  user-owned.
- **CLI surface:** do not expose `--force`, `--allow-dirty-target`, or broader
  category selectors.

## Workflow

1. Run `plan` from the root of this repository. It writes only
   `tmp/local-sync-repos.plan.md` in the target.

   ```bash
   python3 .github/skills/local-sync-repos/scripts/sync_repos.py plan --source-root . --target-repo <path> --format compact
   ```

2. Read the operations. For exact path ownership, action semantics,
   error codes, and convergence criteria, read
   [`references/sync-contract.md`](references/sync-contract.md).
3. If the user explicitly requested `apply`, run it with the same paths:

   ```bash
   python3 .github/skills/local-sync-repos/scripts/sync_repos.py apply --source-root . --target-repo <path> --format compact
   ```

   `apply` is blocked when:
   - no saved plan exists, or its fingerprint does not match the current plan;
   - a dirty target path, including an untracked file, overlaps a planned managed
     mutation.

## Copilot approval posture

`.vscode/settings.json` is a source-managed workspace profile. It carries the
requested `chat.permissions.default` and approval settings as exact JSON values.
`chat.permissions.default` applies only to the deprecated Local harness. Copilot
sessions read `chat.defaultConfiguration` instead.

| Term | Meaning |
| --- | --- |
| `Agent` | A general-purpose role that invokes enabled tools; not an approval policy. |
| `Manual permissions` | Earlier `Default Approvals`. The user reviews actions that no rule or saved approval covers. |
| `Assisted permissions` | A model decides which actions the user must review. |
| `Allow all` | Earlier `Bypass Approvals`. Skips ordinary tool confirmations. |
| `Autopilot` | A mode, not a permission level, in Copilot sessions. It keeps working without waiting for the user. |
| `chat.agent.maxRequests` | Only limits agent-loop requests. It does not disable automatic answers or make the agent wait. |

- Do not select `Autopilot` when a human decision is required.
- Workspace settings apply only to one repository. To apply the posture to every
  workspace, the user copies the profile into VS Code User Settings;
  repository sync never edits the user's home settings.
- Approval settings govern tool execution, not every generated sentence. A
  workflow that must stop after a question also needs an active instruction or
  agent contract that requires waiting for the reply.

## Validation

After changing this bundle, run:

- `python3.13 -m pytest .github/skills/local-sync-repos/tests -q`
- `./.github/tools/run.sh validate-internal-skills --skill local-sync-repos --strict`
- `./.github/tools/run.sh validate-catalog --root . --include-token-risks`
