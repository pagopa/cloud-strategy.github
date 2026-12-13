---
disable-model-invocation: true
name: mattpocock-grill-with-docs
description: A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go.
---

## Interview

Use `/grill-me` to resolve the design. Probe ambiguous domain terms and
boundary cases during the interview. Keep tentative answers in chat.

## Documentation

After the user confirms shared understanding, use the applicable Matt Pocock
skill directly: `/mattpocock-to-spec` for specifications,
`/mattpocock-to-tickets` for implementation tickets, and
`/mattpocock-domain-modeling` for glossaries and decisions. If the agent cannot
invoke a named skill, read its available `SKILL.md` and apply its instructions.
Use the applicable skill's placement rules to resolve the proposed paths.

Show the exact files and proposed changes. Write only the explicitly approved
batch; agreement on the design does not authorize file changes. Do not migrate
existing records or write a separate interview checkpoint.
