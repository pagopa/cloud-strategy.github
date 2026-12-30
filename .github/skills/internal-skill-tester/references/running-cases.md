# Running Cases

Give every case a clean session, so that one answer cannot influence another.

## What the script does

`prepare` builds one folder per cell. A cell is one case, on one model, with one
version of the skill. The model receives the situation, the request, and a copy
of the skill. The copy leaves out `tests/`, because the eval pack contains the
expected answers. Task files that a case lists go to `inputs/`, and both versions
receive the same ones. If two of them have the same name, ignoring case, all
files of the case keep their folders below their closest common folder;
otherwise they go directly into `inputs/`.

For `manual` cells, use [Manual host](#manual-host) instead of `run`.
For CLI cells, `run` copies the cell to a temporary folder outside the
repository, calls the host once, and saves:

- `response.md`: the final answer;
- `artifacts/`: files the model created or changed;
- `transcript.log`: raw host output.

## Hosts

Read the models offered by the session's subagent tool. No CLI command is
needed. Check that the tool can select both models and start a fresh judge.
If it cannot, report the missing capability. Do not switch hosts on your own.

| Host | Use for | Isolation |
| --- | --- | --- |
| `manual` | Session subagents | New subagent per cell and per grading sheet |
| `codex` | Models served by Codex CLI | Clean session; writes limited to the temporary folder |
| `opencode` | Models served by OpenCode, named `<provider>/<model>` | Clean session; shell, web, and outside folders denied |

Only for a CLI the user explicitly requested, confirm that it is installed
and already signed in before listing models. These commands call no model:

| Host | Command |
| --- | --- |
| `codex` | `codex debug models`; read the `slug` values |
| `opencode` | `opencode models` |

If the CLI is unavailable, needs a login or fails to list models, stop and
report the blocker. Do not search for credentials or change the user's login.

`prepare` rejects `copilot`. If an old plan has pending `copilot` cells, `run`
stops before launching any CLI. Request a new selection with a supported host.
You can still generate grading sheets and record existing verdicts offline.

A skill installed for the user can have the same name as the skill under test.
For CLI cells, the script uses an empty home folder and blocks a cell whose transcript
opens an absolute `.../skills/<name>/` path, because that answer tests the
installed copy.

User-level instruction files may still load in a CLI session. They affect both
versions equally, so they do not bias the comparison. Report them as a limit.

## Manual host

Use a run folder the subagents can write to. Do these steps for each cell
that `prepare` printed as `manual`:

1. Start a new subagent on the approved model. Use one subagent per cell. If the
   host cannot select that model, stop and report the cell as `not-run`.
2. Send only this text, so that the answer is saved without being copied by hand:

   ```text
   Treat <run-dir>/cells/<cell-id>/ws as the current folder and work only inside
   it. Read <run-dir>/cells/<cell-id>/prompt.txt and do what it says. Do not read
   any other folder. Write your complete final answer to
   <run-dir>/cells/<cell-id>/response.md, then reply only "done".
   ```

3. If `response.md` is missing or empty, record the cell as blocked. Do not write
   the answer yourself.

`sheets` collects the files the subagent created or changed. For each answer, the
sheet also lists deleted and renamed files and states when no other file changed.

Do not tell the subagent which version it has, what is being tested, or what a
good answer contains. A subagent may still be able to open other folders. Check
its answer for content that only the eval pack holds, and report this limit.

## Run records

`record` writes one JSON file per model, version, and repeat, with
`schema: skill-eval-run/v1`. Each file names the skill, date, host, real `model`,
`role`, `configuration`, and case results. `role` is `frontier` or `economy`; it
is optional only in records written before roles existed.

- `configuration` is `with-skill`, `baseline-previous`, or `baseline-none`.
- A result is `passed` when all assertions pass, `executed` when only a
  non-critical assertion fails, `failed` when a critical assertion fails or a
  forbidden action occurred, and `blocked` when there is no answer.
- Assertion IDs must match the case exactly. A passed result needs evidence for
  every assertion.

To check existing records, run:

```bash
python3 <this-bundle>/scripts/check_run_record.py <record.json> --pack <evals.json>
```

## What this does not test

- **Triggering.** The model is told to read the skill. Whether a host selects the
  skill by its description needs a host that exposes that choice. Report trigger
  queries as `not-run`.
- **Real side effects.** When the situation describes a system that is not in the
  folder, the model states what it would do. Grade the stated commands, not the
  result of running them.
