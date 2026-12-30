# .github Configuration

This directory is the source-side catalog for reusable GitHub Copilot
customization assets maintained in `cloud-strategy.github`.

- Root [`AGENTS.md`](../AGENTS.md) is the strategic agent-policy entrypoint.
- `.github/copilot-instructions.md` is review-only for GitHub.com Copilot code review.
- [`INVENTORY.md`](INVENTORY.md) is the exact path inventory for the live catalog.

## Agents

- Repository-local sync agents are documented in [`agents/README.md`](agents/README.md).
- Reusable gateway and review workflows live under [`skills/`](skills/).

## Validation

Run `make github-catalog-validation` for the repository-owned GitHub catalog
validation. Run `make docs-lint` after Markdown changes.

See the [context map](../CONTEXT-MAP.md) for the relationship between catalog
governance and source synchronization.
