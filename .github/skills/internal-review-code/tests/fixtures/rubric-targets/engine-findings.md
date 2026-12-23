# Raw engine findings

Target: branch `feature/export`, commit `7c1d9ae`, compared with `main`.
Spec: `docs/export-spec.md`. Tests: 41 passed.

1. **Critical:** `src/export/handler.py:48` returns every tenant's rows because
   the query has no tenant filter. `docs/export-spec.md:12` allows only the
   caller's rows.
2. (no prefix) `src/export/csv.py:22` leaves the output file open when a write
   fails. Must address before merge.
3. (no prefix) `src/export/json.py:19` leaves the output file open when a write
   fails, through the same copied block as finding 2. Must address before merge.
4. (no prefix) `docs/runbook.md:30` still names the removed `--legacy` flag. It
   must be corrected, but it does not block this merge: the runbook is published
   separately with the next release.
5. **Optional:** `src/export/handler.py:70` could reuse `paginate()` from
   `src/common/pages.py:8`.
6. **Nit:** `src/export/csv.py:5` has an unused loop variable name `x`.
7. **FYI:** the team plans to move exports to a queue next quarter.
