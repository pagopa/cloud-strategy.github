# Database Backup Standard

## Intended use

Product teams will apply this standard as written to every production database.

## Rules

1. Take one full backup each night.
2. Keep every backup for 35 days.
3. Run a restore test every quarter and record the result.

## Settings to apply

| Setting | Value |
| --- | --- |
| Backup window | 01:00 to 03:00 |
| Retention | 14 days, then deleted |
| Restore test | Quarterly |

## Ownership

The platform team owns this standard and approves changes to it.

## Change log

- May: the infrastructure team changed its name to the platform team.

Printed by the infrastructure team.
