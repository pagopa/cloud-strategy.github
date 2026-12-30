# Move, delete and recover

## Transactions

Review the preview and obtain consent before applying its exact digest. Show
the paths, changed links, and residual references. `move` rewrites resolvable
relative Markdown links, including reference definitions and links from
temporary tickets. It reports but does not rewrite HTML, root-relative or plain
text references, ambiguous paths, or links inside skill bundles, `sources/`
and `generated/`. Report explicit exclusions and manual work. Do not infer
successful repairs for unread areas. Use `check` after applying the operation.

`move`, `delete` and `install` use a local lock and private, git-ignored
recovery data under `tmp/.knowledge-state/`. Writes are atomic per file, not
across a batch. If interrupted, run the same command with `--resume` or
`--rollback`, the same `--root`, and no paths, apply flag or digest. If a file
no longer matches a known state, stop and report it. Recovery data is removed
after verified completion; trash remains until separately approved purging.

## Delete and review residues

Propose archival first if the document has historical value. A genuine deletion
requires the exact file and plan, including incoming links and residue risks.
Use `--include-protected` only for a named source or accepted decision that
the user explicitly requests to delete. An ADR without a recognized status
counts as accepted. Do not delete generated or skill files with this tool.

Clean, unfiltered HEAD bytes can be recovered from Git. Other files go to a
private trash, including modified, staged and untracked files. Report exact
copies, references, trash and recovery state separately from areas not
verified, including Git history, graphs, derived files and external areas.

If asked for wider removal, list every place where the content can remain. If a
copy is in the trash, do these steps in the same answer:

1. Preview with `knowledge delete --root <repo> --purge`. If an operation was
   interrupted, agree on `--resume` or `--rollback` first.
2. Say that the purge empties the whole trash, not one file, and name the other
   files that it removes.
3. Ask the user to approve that purge. The request for wider removal is not this
   approval, and describing the purge does not replace the question.

Apply the purge only if the entire preview is approved. Never rewrite Git
history. Identify graph or generated artifacts that need regeneration, but
do not send material to a model for that purpose without separate consent.
