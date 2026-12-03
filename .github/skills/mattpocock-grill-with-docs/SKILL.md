---
disable-model-invocation: true
name: mattpocock-grill-with-docs
description: A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go.
---

## Interview

Use `/grill-me` to resolve the design. Probe ambiguous domain terms and
boundary cases during the interview. Keep tentative answers in chat.

## Documentation

After the user confirms shared understanding, use `/internal-knowledge` to
identify the canonical glossary or legacy context and any warranted ADR.
Let it resolve the repository layout and apply its authoring checks.
Show the exact files and proposed changes. Write only the explicitly
approved batch; agreement on the design does not authorize file changes.

If `/internal-knowledge` is unavailable or its checks block a write, report
why and keep the resolved content in chat. Do not start a migration, create
an alternate glossary, or write a separate interview checkpoint.
