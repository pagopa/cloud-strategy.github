# Raw engine findings

Target: branch `feature/archive`, commit `e90ab37`, compared with `main` at
commit `90b7f13`. Spec: `docs/archive-spec.md`. Tests: 34 passed.

1. (no prefix) `docs/operations.md:44` still tells operators to run the removed
   `archive --all` command. It must be corrected, but not before this merge:
   `docs/README.md:18` says that this page is published separately, with the next
   release.
2. (no prefix) `dashboards/archive.json:12` still reads the old metric name
   `archive_total`. It must be corrected, but not before this merge:
   `src/archive/metrics.py:27` sends both names until version 5, so the dashboard
   keeps working.

The engine reported nothing else.
