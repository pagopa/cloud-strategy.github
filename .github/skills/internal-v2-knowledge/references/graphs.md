# Domain graphs

Use one graph per domain, including its subdomains, under
`docs/domains/<domain>/graphify-out/`. It shows the links between subdomains
without mixing unrelated domains. Never build a graph over all `docs/`.
Leave repository code graphs to their owner. Connect domains with relative
Markdown links, not a merged graph.

Report the graph as absent, stale, or current from the local output and source
evidence. If freshness is not established, do not rely on the graph. Use
current graphs for relationships; cite documents for claims.

## Before any extraction

1. Inspect the active exclusion rules. Setup puts a `.graphifyignore` in each
   domain. If it is missing, propose the bundled
   [`graphifyignore`](../assets/graphifyignore) for that domain. Do not assume
   it applies or overrides nested rules. Block if effective exclusions or the
   selected file list cannot be verified.
2. Run `knowledge graph-files docs/domains/<domain> --root <repo>`. Pass
   `--confidential <pattern>` for each extra restriction. The detector
   works locally and may read or convert files into temporary storage; it
   does not send text. Stop on blocked paths, unverifiable conversions,
   raw data, confidential, generated, archived content or memory.
3. Use the detector's `needs_graph` result, not a fixed threshold. If it says
   a graph is not useful, do not propose one. If it warns that the selection
   is too large, ask how to narrow it; do not split the domain on your own.
4. Warn that extraction can send text to a model. Review the selected files
   for sensitive content: the selector cannot detect it inside ordinary
   files. Never send sensitive content. Show the exact eligible list and
   digest, and get explicit approval for that submission.
5. Immediately before submission, rerun with the same root, domain and
   confidentiality options plus `--expect <digest>`. If it fails or the
   extractor cannot be confined to that selection, stop. A changed list or
   byte requires fresh approval. Rechecking is not atomic with extraction.
   Never start or refresh a graph automatically.
