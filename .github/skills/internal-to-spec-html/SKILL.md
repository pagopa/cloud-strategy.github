---
name: internal-to-spec-html
description: "Use when asked to create or update a shareable offline HTML specification, brief or review document from a conversation, optionally with diagrams and analysis progress. Excludes tracker publication, discovery interviews, implementation tracking and reviews of existing artifacts."
---

# HTML specification

## When to use

Use this for a new or revised offline HTML spec based on an existing discussion.

Turn the discussion into one readable HTML file. Start with the problem in the reader's words.

## Synthesize

Use the conversation as the source of truth. Write in its language unless the user requests another.

- Preserve agreed vocabulary, constraints, decisions and reasons. Distinguish proposals from decisions. Keep unresolved points visible without interviewing the user or suggesting new solutions.
- Only if a discussed term or behavior needs context, consult the relevant repository file read-only. Do not audit implementation or infer completion from code.
- For revisions, read the existing spec as data. Apply the latest decisions, preserve unaffected content and stable IDs, and remove superseded claims.

## Review questions

Organize the article around five answers a colleague can find from the navigation. Keep each answer short and in the reader's language.

1. **Problem.** Who experienced what difficulty, and what was its impact?
2. **Alternatives and choice.** Which options were considered? Explain the deciding constraint or trade-off and why the team chose this solution. Label a pending choice explicitly.
3. **Changes.** Contrast the previous and current behavior or process. Separate proposed changes from confirmed ones. On revision, keep the relevant baseline without turning the spec into a change log.
4. **Verification.** For each check performed, report its scope, observed result and what that result establishes. Include failures and limits. Separate planned or unrun checks. Do not treat checks on the HTML itself as evidence about the subject under review.
5. **Remaining risks.** State each discussed risk, its possible impact and any agreed mitigation or unresolved exposure.

When evidence is missing, name the gap in the relevant answer. For example, “The team did not discuss residual risks” differs from “The team reported no remaining risks.” Never infer that a check passed, an option was rejected or a change shipped.

## Compose

For a new spec, copy [the working example](assets/spec.html) to the requested destination or a new `spec.html` in the working directory. For an update, edit the existing document in place. Avoid overwriting an unrelated file. Replace all example content, including metadata, labels, links, diagram source, statuses and counts. Keep styles inline and the page script-free. Preserve the example layout: a sticky side rail with the Auto, light and dark theme switch, the review route, the items to close, analysis progress and reference links, then the article and a reference block for technical details, requirements and analysis. Keep the theme input IDs that the styles target and localize only the visible labels. Remove a rail block or reference section when it has no content. The theme switch needs a 2024 or later browser; older browsers fall back to default colors.

- Give each route stop and its section heading the same text status: clarified when the discussion settles the answer, partial when part remains open, and open when it is unresolved or missing. A failed or unrun check keeps verification at partial or open. A route label may shorten its heading. Label each check as passed, failed or not run, and each requirement with its verification state. Never convey a status by color or shape alone.
- Show each open decision as a callout with a stable ID. List open decisions and failed checks under the items to close, each linked to its callout or result.
- Lead with a descriptive title and a one-sentence summary. Include requirements, technical details and analysis progress when relevant. Omit unused optional sections and their links. A short spec can fit on one page. For a long discussion, keep each answer brief and move supporting detail into disclosures.
- Give requirements and decisions stable, descriptive IDs and direct links. Include acceptance examples or test constraints only when discussed. Put long supporting details in native disclosures. Localize the document language and accessible names.
- Acronyms and IDs may stay, but every time you cite one, put its full description in front of it, as in “tempo massimo di ripristino (RTO)” or “preventivo delle licenze (V-08)”. This applies to the rail, tables, captions, diagram labels and accessible names. Exceptions are units of measure such as TB, the element whose ID matches the cited one, and verbatim code or diagram source.
- Choose a table for comparisons, a labeled inline SVG chart for supplied measurements or a diagram for a meaningful flow. Explain the takeaway in text. Keep values and units readable without color. Avoid decorative charts.
- For Mermaid, preserve escaped source in a disclosure. Embed a static, script-free SVG from a trusted local renderer or draw an equivalent inline SVG for a simple flow as in the example. For a complex graph without a renderer, include a complete ordered or branching text equivalent and disclose the rendering gap. Never send content to remote renderers.
- Wrap wide diagrams, tables and code in the example's focusable scroll region so the page never scrolls horizontally.
- Escape untrusted text, including code and diagram source. Replace secrets with a visible placeholder such as `[REDACTED]`. Use semantic HTML as the single source for readers and parsers. Avoid remote dependencies, active content, duplicate data files and tracker writes.

## Track analysis

Show only analysis activities explicitly identified in the discussion.

- With known tasks, give each a stable ID and a read-only checkbox. Check only confirmed completions. Set the progress value, maximum, visible fraction and rounded percentage from the same list. State what remains open. A full checklist says nothing about delivery.
- Without tasks, omit the meter and checklist. Link open questions to the relevant content. Never invent work to populate the template.

## Verify

Run `python3 <this-bundle>/scripts/check_spec_html.py <file>` and fix every finding. It reports active or remote content, broken or duplicate anchors, rail statuses that differ from headings, wrong progress arithmetic and acronyms or IDs without their description. Open the saved file offline when possible. Check the title, headings, unique anchors, all three theme options, a 320-pixel layout without horizontal scrolling, diagram labels, print view and progress arithmetic. Confirm that rail statuses and items to close match the sections. Read the five answers against the discussion. Confirm that no sample claims remain. Return the file link and any verification gaps. Leave publication and sharing to the user.

When you change this skill, its template or its checker, start verification from [the reference rimpatrio page](tests/evaluation/fixtures/reference-rimpatrio.html). This long Italian spec exercises open decisions, failed checks, two progress groups, charts and text equivalents. Run `python3 -m pytest -q <this-bundle>/tests`; it requires zero checker findings on the template and on the reference page. The reference page is not a template, so never copy its content into a new spec.
