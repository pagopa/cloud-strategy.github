# Implementation Plan: Service configuration cleanup

Path in the repository: `tmp/.plans/2026-12-19-1015-config-cleanup.md`

Status: current plan, selected in this conversation. Source: the requirements
that the user gave on 2026-12-19. The source has not changed.

## Tasks

### T1: Raise the connection pool

- Acceptance criteria: `config/service.yaml` sets `pool_size: 20`.
- Dependencies: none
- Writable paths: `config/`
- Verification: `python3 tools/check_config.py config/service.yaml`

### T2: Remove the unused region key

- Acceptance criteria: `config/regions.yaml` has no `legacy_region` key.
- Dependencies: T1
- Writable paths: `config/`
- Verification: `python3 tools/check_config.py config/regions.yaml`

## Progress

- [ ] T1
- [ ] T2
