# Shell Operator Output Guidance

Load this reference when a Bash or POSIX shell entrypoint reports multi-step
work, diagnostics, or results to an operator.

## Contents

- [Ownership and output flow](#ownership-and-output-flow)
- [Mutating operator workflow](#mutating-operator-workflow)
- [Lifecycle and human logs](#lifecycle-and-human-logs)
- [Diagnostics and summaries](#diagnostics-and-summaries)
- [Compact, quiet, and verbose output](#compact-quiet-and-verbose-output)
- [Continuing after failures](#continuing-after-failures)

## Ownership and output flow

- Keep these responsibilities distinct: argument parsing, selector resolution,
  execution and scheduling, lifecycle events, result collection, human
  rendering, machine-readable output, and explicitly requested artifacts.
- The shell entrypoint owns its output contract. The caller may forward output
  or choose a supported format. It must not reinterpret the script's selectors,
  statuses, schemas, or result meaning.
- Execution must not depend on terminal visibility, color support, or the
  selected human-output projection.
- Keep machine-readable results plain and stable.
- Create files only when a caller explicitly requests them.
- Use the script's existing shell dialect and project-specific options. This
  reference adds no library or universal flag.

## Mutating operator workflow

Use this order for operator-visible mutations:

1. Show target context: account or environment, scope, and selected targets.
2. Present a non-mutating plan of intended changes and material risks.
3. When the chosen flow is interactive, request proportionate confirmation
   immediately after the plan, before execution or unrelated narration.
4. Execute only the authorized plan, recording command results per target.
5. Check final state against the intended effects with non-mutating reads.
6. Render a separate outcome report from the command and verification evidence.

### Confirmation

- For fixed bounded targets, a simple yes/no prompt with default no is
  appropriate. Decline or EOF must leave state unchanged.
- Choose stronger confirmation only when risk warrants it.
- Preserve an established non-interactive authorization contract. Do not impose
  interactive defaults or typed phrases on every script.
- If the target or plan materially changes, renew authorization before mutation.

### Verified effects

- Request acceptance is not proof of effect, and an error is not proof of no
  effect.
- Record command acceptance/errors separately from verified effects, newly
  created or partial state, and unverified state.
- Bound verification waits. When state cannot be established, report it as
  unverified, not successful.
- The final report must retain those distinctions and any evidence-based next
  step.

### Child stdin

- Keep selector loops and confirmation/control input separate from child stdin.
  Do not let children consume remaining selectors or prompt responses.
- When a child may read stdin but needs no input, redirect it from `/dev/null`.
- When a child needs data, supply a separate explicit stream or descriptor.
- Exercise this boundary with a local stdin-consuming stub, not a live provider.

## Lifecycle and human logs

- For each selected unit in a multi-step command, record `started` when it
  begins and one terminal state when it ends: `passed`, `failed`, `warning`, or
  `skipped`. Keep both events concise, and keep them for every selected unit,
  including failures and skips.
- Include the unit category and selector. Add `[n/N]` when position helps.
- For a long-running unit, write `heartbeat` only when it reports measured
  progress. Bound heartbeat frequency and output using project-specific choices.

Emoji and encoding:

- Use deliberately sparse emojis as phase/status cues paired with words, such as
  `▶️ execution`, `✅ passed`, or `⚠️ unverified`.
- Prefer a cue at a phase boundary or a material outcome. Do not decorate every
  target line or repeat markers as clutter. Plain state words keep dense
  per-unit logs readable.
- If the active output encoding cannot represent Unicode, print the word alone.
  Do not use ASCII art.
- `--no-color` and `NO_COLOR` disable ANSI styling only. They do not remove emoji
  or state words.
- Keep emoji out of machine-readable payloads and preserve existing
  stdout/stderr routing and quiet contracts.

A portable event can use `printf`:

```sh
printf '%s\n' '▶️ execution'
printf '%s\n' 'started · [1/3] cache/dev'
printf '%s\n' 'failed · [1/3] cache/dev · exit=1'
```

## Diagnostics and summaries

- Choose diagnostic-count and raw-output-size limits for the project and apply
  them per unit.
- Bound diagnostic excerpts and captured raw output. When a limit is reached,
  show how many lines or bytes were omitted, such as `… omitted 1200 bytes`. The
  limit alone is not enough.
- Preserve every unit's status and every failure and skip in human and
  structured results even when diagnostic detail is bounded.
- Omit unavailable fields rather than inventing values. Do not infer a cause
  that the command did not establish.
- Redact sensitive values before rendering.
- Provide an explicit project-owned option or result path for full detail. Write
  a diagnostic artifact only when requested.
- Finish with counts by state and failures grouped by category or selector. Add
  a next action only when evidence supports a concrete, verifiable step.

For example:

```text
summary: passed=2 failed=1 warning=0 skipped=1
failures: terraform/identity=1
next: rerun the failed selector with the owning tool's documented command
```

## Compact, quiet, and verbose output

Default human output:

- Default human output should be compact without requiring a new flag.
- Show shared context once, then use readable, unambiguous target names.
- Avoid repeated UUIDs and full resource IDs. Include them when needed to resolve
  ambiguity, in relevant diagnostics, or on explicit verbose output.
- Compactness must not hide material failures, partial effects, or unverified
  state.

Options:

- **`--compact`:** a new, high-volume terminal interface may consider it as a
  terminal-only projection when measured output volume justifies it. Compact
  output preserves each unit's lifecycle state. It does not change selectors,
  work units, scheduling, concurrency, exit codes, machine-readable output, CI
  formats, Markdown, or artifacts.
- **`--quiet`:** keep it separate. It may suppress routine narration, but it must
  retain lifecycle states, failure and skip records, and the final summary.
- **`--verbose`:** use it, or another explicit project-owned option, to request
  additional diagnostic detail.
- **`--format compact`:** an existing one is a public interface. `SKILL.md` states
  how to preserve it.

`--quiet`, `--verbose`, and other project-owned detail options do not select
different work or alter machine-readable results.

When a real CI consumer exists and the script supports a CI format,
choose that format explicitly before auto-detection. A terminal-only compact
projection is not a CI-format substitution.

## Continuing after failures

- Choose fail-fast behavior for mutating or unsafe work from its actual side
  effects and recovery properties.
- Do not add a universal fail-fast default or flag.
