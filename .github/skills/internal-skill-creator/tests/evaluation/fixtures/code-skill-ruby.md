---
name: internal-ruby
description: Use when creating, editing, or reviewing Ruby application code, gems, or their tests.
---

# Internal Ruby

Produce Ruby code that is easy to change, with proof that it works.

## When to use

- Ruby classes, modules, services, and their tests.

## When not to use

- Shell scripts and container images: leave them with their own owner.

## Rules

- Check external input where it enters the program. Reject a missing, wrong-type, or
  out-of-range value before the first write.
- Keep the state of an order in one `status` field, not in several booleans. A refused
  change of status raises an error and leaves the record as it was.
- Raise a specific error class. Never rescue `Exception`.
- For a test, name the defect that it must find, compare the exact records, and
  calculate the expected value by hand. Use the values on both sides of a limit.

## Workflow

1. Read the class to change and its callers.
2. Follow the style of the code that is already there.
3. Make the change and run the tests of the class, then the full suite.

## Report

List the changed files and each command with its observed result.
