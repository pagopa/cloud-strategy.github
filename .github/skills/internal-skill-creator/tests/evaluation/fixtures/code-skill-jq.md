---
name: internal-jq-filter
description: Use when writing or changing one jq filter that turns a JSON document into another one.
---

# Internal jq Filter

Produce one jq filter that returns the requested JSON, with proof on a sample.

## When to use

- One filter in one `.jq` file or in one command line. Each filter has one caller, the
  command that runs it, and calls no other file.

## When not to use

- JSON grammar or encoding: leave it with the owner of the format.

## Rules

- Ask for a sample of the input if none is available.
- Use `--arg` for a value that comes from the user. Never paste it in the filter.
- Prefer a filter of a few lines. jq has no static types.

## Workflow

1. Read the sample and write the expected output by hand.
2. Follow the filters that are already in the repository.
3. Write the filter, run it on the sample, and compare the complete output.

## Report

Show the filter, the command, and the observed output.
