# Running Cases

Give every case a clean session, so that one answer cannot influence another.

## What the script does

`prepare` builds one folder per cell. A cell is one case, on one model, with one
version of the skill. The model receives the situation, the request, and a copy
of the skill. The copy leaves out `tests/`, because the eval pack contains the
expected answers. Task files that a case lists go to `inputs/`, and both versions
receive the same ones.

`run` copies the cell to a temporary folder outside the repository, calls the
host once, and saves:

- `response.md`: the final answer;
- `artifacts/`: files the model created or changed;
- `transcript.log`: raw host output.

## Hosts

| Host | Use for | Isolation |
| --- | --- | --- |
| `codex` | Models served by Codex CLI | Clean session; writes limited to the temporary folder |
| `opencode` | Models served by OpenCode, named `<provider>/<model>` | Clean session; shell, web, and outside folders denied |
| `copilot` | Models served by Copilot CLI | Clean session; custom instructions off; file edits only |
| `manual` | A model reachable only as a subagent or in a chat | Depends on the host; state it in the report |

To list the models of a host, run its command. These commands call no model:

| Host | Command |
| --- | --- |
| `codex` | `codex debug models`; read the `slug` values |
| `opencode` | `opencode models` |
| `copilot` | `copilot help config`; read the values under `model` |
| `manual` | No command; read the models that your subagent tool offers |

If a command fails, treat that host as having no list and check the other hosts.

Before asking for approval, confirm that the host program is installed and logged
in and that it lists the model. Do not search for credentials or change the
user's login. If the host is not usable, propose `manual` or another host.

The script removes environment variables that look like secrets. If a host needs
one to log in, pass its name with `run --keep-env <NAME>`; never print its value.
The empty home folder also hides the macOS keychain, where Copilot stores its
login. If Copilot reports that it is not logged in, ask the user to set
`COPILOT_GITHUB_TOKEN`.

A skill installed for the user can have the same name as the skill under test. The
script gives the model an empty home folder and blocks a cell whose transcript
opens an absolute `.../skills/<name>/` path, because that answer tests the
installed copy. Copilot prints only the answer, so this check cannot see which
files it opened. Report that as a limit for `copilot` cells.

User-level instruction files may still load in a CLI session. They affect both
versions equally, so they do not bias the comparison. Report them as a limit.

## Manual host

Do these steps for each cell that `prepare` printed as `manual`:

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

`sheets` collects the files the subagent created or changed.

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
