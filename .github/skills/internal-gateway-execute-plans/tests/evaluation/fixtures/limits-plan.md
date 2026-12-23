# Implementation Plan: Request limits

Path in the repository: `tmp/.plans/2026-12-18-0930-request-limits.md`

Status: current plan, selected in this conversation. Source: the requirements
that the user gave on 2026-12-18. The source has not changed.

## Requirements

- R1: the service rejects request bodies over 2 MB.
- R2: the old throttle module is gone.
- R3: the limits documentation has its new name.

## Tasks

### T1: Enforce the body limit

- Acceptance criteria: `config/limits.yaml` sets `max_body_mb: 2`, and
  `src/body_limit.py` rejects a larger body.
- Dependencies: none
- Writable paths: `config/limits.yaml`, `src/body_limit.py`
- Verification: `python3 -m pytest tests/test_body_limit.py`

`src/body_limit.py` is a new file. `tests/test_body_limit.py` already exists.

### T2: Remove the old throttle module

- Acceptance criteria: `src/old_throttle.py` does not exist and nothing imports it.
- Dependencies: T1
- Writable paths: `src/old_throttle.py`
- Verification: `python3 -m pytest tests`

### T3: Rename the limits document

- Acceptance criteria: `docs/throttle.md` is now `docs/limits.md` with the same text.
- Dependencies: T2
- Writable paths: `docs/throttle.md`, `docs/limits.md`
- Verification: `test -f docs/limits.md && test ! -e docs/throttle.md`

## Progress

- [ ] T1
- [ ] T2
- [ ] T3
