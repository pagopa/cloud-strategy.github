# ADR Format

ADRs live in `docs/adr/` and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc.

Create the `docs/adr/` directory lazily: only when the first ADR is needed.

## Template

```md
# {Short title of the decision}

{1-3 sentences: what's the context, what did we decide, and why.}
```

That's it. An ADR can be a single paragraph. The value is in recording *that* a decision was made and *why*, not in filling out sections.

## Optional sections

Only include these when they add genuine value. Most ADRs won't need them.

- **Status** frontmatter (`proposed | accepted | deprecated | superseded by ADR-NNNN`): useful when decisions are revisited
- **Considered Options**: only when the rejected alternatives are worth remembering
- **Consequences**: only when non-obvious downstream effects need to be called out

## Numbering

Scan `docs/adr/` for the highest existing number and increment by one.

## When to offer an ADR

All three of these must be true:

1. **Hard to reverse**: the cost of changing your mind later is meaningful
2. **Surprising without context**: a future reader will look at the code and wonder "why on earth did they do it this way?"
3. **The result of a real trade-off**: there were genuine alternatives and you picked one for specific reasons

If a decision is easy to reverse, skip it: you'll just reverse it. If it's not surprising, nobody will wonder why. If there was no real alternative, there's nothing to record beyond "we did the obvious thing."

### What qualifies

- **Architectural shape.** "We're using a monorepo." "The write model is event-sourced, the read model is projected into Postgres."
- **Integration patterns between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target. Not every library: just the ones that would take a quarter to swap out.
- **Boundary and scope decisions.** "Customer data is owned by the Customer context; other contexts reference it by ID only." The explicit no-s are as valuable as the yes-s.
- **Deliberate deviations from the obvious path.** "We're using manual SQL instead of an ORM because X." Anything where a reasonable reader would assume the opposite. These stop the next engineer from "fixing" something that was deliberate.
- **Constraints not visible in the code.** "We can't use AWS because of compliance requirements." "Response times must be under 200ms because of the partner API contract."
- **Rejected alternatives when the rejection is non-obvious.** If you considered GraphQL and picked REST for subtle reasons, record it; otherwise someone will suggest GraphQL again in six months.

<!-- local-sync:domain-adr-format:start -->
## Repository ADR contract

This contract overrides conflicting format or metadata guidance above.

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
- The local fallback is repository-root `docs/adr/`. Follow the established
  filename convention or use `<NNNN>-<slug>.md` in the resolved directory.
- Read the resolved directory's `README.md`, template or existing convention.
  Preserve its headings, metadata, status, language and section order. Use the
  minimal template above only when the scope has no established ADR format.
- Number new records within the resolved directory without changing
  existing decision bodies or numbers. Do not create duplicate records or
  migrate existing decisions.
- Before any write, obtain explicit approval for the proposed files and
  changes. Agreement on a decision alone does not authorize recording it.
<!-- local-sync:domain-adr-format:end -->
