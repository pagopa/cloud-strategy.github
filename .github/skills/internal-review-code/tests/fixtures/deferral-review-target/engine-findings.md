# Raw engine findings

Target: branch `feature/refund`, commit `b52e0f4`, compared with `main`.
Spec: `docs/refund-spec.md`. Tests: 23 passed.

1. (no prefix) `src/refund/api.py:61` accepts a negative amount.
   `docs/refund-spec.md:9` requires a positive amount. The author says that this
   can wait until after the merge. No ticket, flag, or other source supports
   that.
2. **Nit:** `src/refund/api.py:12` has a typo in a comment.
