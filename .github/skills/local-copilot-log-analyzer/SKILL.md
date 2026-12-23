---
name: local-copilot-log-analyzer
description: Use when analyzing GitHub Copilot Chat debug logs or prompt exports in this repository, especially for low-token diagnosis of token usage, model calls, tool spans, or oversized results.
---

# Local Copilot Log Analyzer

Produce a low-token diagnosis of GitHub Copilot Chat debug logs or prompt
exports, backed by bounded aggregates and the evidence path. This skill owns that
workflow in this repository. It loads no other skill.

## When to use

- The user wants to inspect Copilot Chat debug logs, prompt exports, token
  usage, model-call counts, tool spans, or oversized result payloads.
- The evidence is already in local files, and bounded aggregates must come
  before raw records.
- The task needs this repository's Copilot log-analysis workflow, not a change to
  the analyzer.

## When not to use

- The request changes the analyzer implementation: edit
  `scripts/analyze_copilot_debug_log/` directly.
- The user already asked for a full raw dump and explicitly accepted the extra
  token and context cost.
- The task cannot be grounded in local debug-log or prompt-export files.

## Rules for every run

- **Wrapper only:** run the bundle-local `scripts/run.sh`. Do not recreate its
  parser or aggregation in ad-hoc scripts or one-off shell pipelines.
- **Raw bodies stay out by default:** exclude raw prompt, response, reasoning,
  user-request, and tool-result bodies from the output.
- **Dumps:** avoid full JSON dumps, full prompt bodies, and full log bodies unless
  the user explicitly asks or no other way isolates the exact anomaly.

## Workflow

Start from aggregates, then open only the slice that decides the question.

1. Confirm the input path and kind: `prompt-exports` or `debug-logs`.
   `debug-logs` accepts direct `.jsonl` paths as well as existing JSON, OTLP,
   legacy-session, and prompt-export inputs.
2. Run the wrapper from the folder that contains this `SKILL.md`. Prefer its
   bounded `markdown` or `json` output when the input fits the tool contract:

   - `bash scripts/run.sh prompt-exports <file>`
   - `bash scripts/run.sh debug-logs <file> --format markdown`

   If the wrapper surface is unclear, run
   `./.github/tools/run.sh analyze_copilot_debug_log --help` from the repository
   root. If a run exits 1, report its one-line error, which names the file and
   position without the content, and stop.
3. Read the aggregates first: file size, prompt or token aggregates, model-call
   counts, tool-span counts, and result-size summaries. Then take the smallest
   targeted slices that can prove or disprove the current hypothesis.
4. If the user explicitly asks for deeper output, name the token or context
   impact before expanding. Keep the next slice bounded to the missing evidence.
5. Report the conclusion with the fields below.

## Report

- **Evidence path:** input file, wrapper command, output format, and the exact
  aggregate or slice that supported the conclusion.
- **Measurements:** cache-read tokens, uncached input tokens, output tokens, and
  AIU, separately when present. Treat gross cumulative input as context volume,
  not realized savings.
- **Optimization claims:** require a before/after run; otherwise label the claim
  as an upper bound.

## Validation

After changing this bundle, run:

- `bash scripts/run.sh prompt-exports --help`
- `bash scripts/run.sh debug-logs --help`
- `./.github/tools/run.sh analyze_copilot_debug_log --help`
- `python3 -m pytest .github/skills/local-copilot-log-analyzer/tests/scripts -q`
