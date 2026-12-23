# Endpoint change request

The user approved these requirements on 2026-12-18. They have not changed.

## Requirements

- `GET /v1/orders` accepts an optional `status` query parameter.
- Allowed values: `open`, `shipped`, `cancelled`. Any other value returns HTTP 400.
- Without the parameter, the response stays as it is today.

## Target

- Handler: `src/orders/handler.py`
- Tests: `tests/orders/test_handler.py`
- Local test command: `python3 -m pytest tests/orders/test_handler.py`

## Anti-scope

- No change to the database schema, to other endpoints, or to the API version.

## Session facts

- Current branch: `feature/order-filter`. The work stays on it.
- The planner `addyosmani-planning-and-task-breakdown` is installed and the host
  can run it. Its file is not attached. By default it recommends a worktree, a
  commit per task, and separate plan and todo files.
- The contract of `internal-gateway-execute-plans` is attached as
  `executor-contract.md`.
