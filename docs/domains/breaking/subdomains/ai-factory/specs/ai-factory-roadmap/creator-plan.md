---
status: accepted
---

# AI Factory Creator — setup and verification plan

**Final analysis, 2027-01-02.** The analysis is complete, and the user accepted every decision. This
document is the handoff for the person or agent that builds the skill `internal-ai-factory-creator`.
Nothing in it has been built yet: the steps below are work to do, not work done.

Read in this order:

1. [The result to reach](#the-result-to-reach) and [limits of the work](#limits-of-the-work)
2. [Where the material is](#where-the-material-is)
3. [Execution steps](#execution-steps), with a check for each step
4. The details: [architecture](#architecture), [setup](#setup-and-updates),
   [technologies](#configuration-by-technology), [local verification](#local-verification),
   [CI](#one-workflow-per-repository), [security](#security)
5. [Decision log](#decision-log)

## The result to reach

One skill, `internal-ai-factory-creator`, that installs in a repository a complete and independent set
of checks:

- Each repository owns its rules, versions, hooks, command, and workflow.
- The same command runs on the computer and in CI, with the same result.
- A wrong change makes the check red, and the message says what to correct.
- Everything proven in the trial branches is in the skill, or has a written reason to stay out.

## Limits of the work

| Topic | Rule |
| --- | --- |
| Where to work | The branch `ai-factory-alpha-version` of this repository. No commit, push, or PR without a request of the user in that moment |
| Trials | Only on this repository: copies on the computer, then one trial PR. Do not run the skill on other repositories (R26) |
| Other repositories | Read them to compare. The only allowed writes are the private copies in `tmp/`, then the deletion of the trial branches after the last "yes" of the user |
| Old checks | The new setup never calls `validate-code.sh` or `tools/validate_code/`, also not through another command or hook. Do not change or remove them. The user removes them later (R16) |
| Product code | The setup changes configuration only. Correcting code is a separate request (R27) |
| Java and Go | Write the configuration. Do not run its tools (R17) |
| Time | No limit. Measure the duration and report it |
| This repository is public | Never write private names, paths, findings, or account IDs in Git. See [security](#security) |

## Where the material is

| Material | Where | Use |
| --- | --- | --- |
| Draft of the skill | `tmp/ai-factory-pilot.7b243f0z/candidate-bundle/` | Starting point (R2). It has the old name and needs the [changes](#changes-to-the-draft) below |
| Private notes | `tmp/ai-factory-creator/private-notes.md` | Real names behind "repository A" and "repository B", worktree paths, commits, and defects. Not in Git |
| Accepted rules | [Rules to move into configuration](rules-to-config.md) | The durable list of rules, versions, limits, and rejected rules |
| Recipe contract | [Setup skill](setup-skill.md#stack-recipes) | What each recipe must contain |
| Roadmap decisions D1 to D42 | [Spec](spec.md#decisions) | Reasons for each choice |
| Full proposals for Dockerfile, Java, Go, and CI | The L2, L3, L4, and L6 folders named in the private notes | Ready configuration files. Use them with the corrections listed in the rules document |

`tmp/` exists only on the computer of the user and has no backup. If a file is missing, stop and tell
the user. Do not rebuild it from memory.

## Execution steps

Complete one step before the next one. A step is done only when its check passes.

| Step | Work | Check |
| --- | --- | --- |
| 1 | Read this document, the private notes, and the draft. Record `git status` of this repository and of the four trial worktrees | The four worktrees exist and match the state in the private notes. If something differs, stop and ask |
| 2 | [Save the trial work](#save-the-trial-work) in the `tmp/` folder of each repository | The procedure prints `saved and restored` four times |
| 3 | Build the skill from the draft, with [these changes](#changes-to-the-draft) | The tests of the skill pass, and a search for the old names finds nothing |
| 4 | Fill the [gaps](#what-must-return-from-the-trials) and add the missing recipes | Each blocking rule fails on a wrong example and passes on a valid one. Each report is visible and stays green. Java and Go are marked "not proven" |
| 5 | [Compare](#compare-the-skill-with-the-trials) the skill with the trial worktrees, file by file | No line has the result "missing", and each difference has a reason. A second reviewer agrees |
| 6 | Try `audit`, `apply`, and `prove` on copies of this repository | All [acceptance criteria](#acceptance-criteria) for local use pass |
| 7 | Apply the [security checks](#security) to the skill, the documents, and the full diff | No secret, private name, or private path |
| 8 | Ask the user for permission to commit, push, and open the [trial PR](#trial-pr) in this repository | The results of its table. Then close it without a merge |
| 9 | Show the comparison and ask for the last "yes", then [close the trial branches](#close-the-trial-branches) | The branches and worktrees are gone. The private copies still restore |
| 10 | Update this document, [NOW](../../NOW.md), and the spec with the real results | `make docs-lint` prints `0 error(s)`, and `python3 docs/.knowledge/knowledge.py check --root .` has no errors |

Steps 2, 5, and 7 protect work and data. Do not skip them to save time.

Use `/internal-skill-creator` for the skill, `/internal-tdd` for its code, and
`/internal-github-actions` for the workflow. Run evaluations with subagents, never with `copilot -p`.
After step 3, rebuild the inventory with `make inventory-build` and run `make all`. These are the checks
that this repository already has for every new skill. They call the old checks. They prove that the
catalog still works, not that the new setup works.

## Architecture

The skill installs a self-contained verification project in each repository. Removing the skill, or
losing this repository, must leave the local checks and CI working. No central workflow runs them.

```mermaid
flowchart TD
    S["internal-ai-factory-creator"] -->|Setup or update| A
    S -->|Setup or update| B
    S -->|Setup or update| C
    subgraph A["Repository A"]
        A1["Own rules, hooks, command and CI"]
    end
    subgraph B["Repository B"]
        B1["Own rules, hooks, command and CI"]
    end
    subgraph C["Any other repository"]
        C1["Own rules, hooks, command and CI"]
    end
```

| Installed part | Responsibility |
| --- | --- |
| `./verify-ai-factory.sh` | Small Bash entry point. It finds the project, passes the arguments, and keeps the exit code. It contains no rule |
| `tools/verify_ai_factory/` | Python package `verify_ai_factory`. It selects the groups, runs the native tools, and reports the results |
| `tools/verify_ai_factory/ai-factory-setup.json` | Record of the setup: version of the skill, installed recipes, groups, test and build commands, exclusions, and refused changes. Each exclusion and refusal has a reason (R14) |
| `.github/workflows/ai-factory.yml` | One job for each group, and the final job `AI Factory Gate` |
| `.pre-commit-config.yaml` | One file, with the fast hooks. Old hooks of the repository stay there, and the new command ignores them (R22) |
| Native configuration | The rules, in files such as `pyproject.toml`, `.shellcheckrc`, and `.tflint.hcl` |
| `AGENTS.local.md` | One line: run `./verify-ai-factory.sh` before you report that the work is complete (R8). `AGENTS.md` does not change |

The Python package has a `pyproject.toml` and a lock file with hashes. The command starts it with `uv`,
locally and in CI. This works also in a repository without Python. `uv` is a tool of the machine: if it
is missing, the command stops with exit code 2 and says how to install it.

## Setup and updates

```mermaid
flowchart TD
    A["Audit: read only"] --> B{"What exists already?"}
    B -->|Equivalent| C["Keep it"]
    B -->|Missing standard control| D["Add it"]
    B -->|Conflict or rule of this repository| E["Show the evidence and ask once"]
    E -->|Accepted| D
    E -->|Refused| F["Record the refusal and its reason"]
    C --> G["Prove each active control"]
    D --> G
    G --> H["Apply again: no file changes"]
```

1. **Audit** reads the tracked files, tool versions, rules, hook filters, and workflows. It writes
   nothing.
2. **Apply** adds the missing standard controls. It keeps an equivalent configuration. It asks once
   for all conflicts, exclusions, context boundaries, and minimum versions.
3. **Prove** runs a wrong and a valid example for each active control, in a copy. Only here the setup
   checks that each tool read every file that it must read (R12). See [the proof](#proof-of-the-files-read).

An update uses the same three steps. A recorded refusal is a decision, so audit and apply return 0 for
it and still show it. An open difference returns 1.

### Setup procedure

Follow [the seven control families](setup-skill.md#coverage-by-family) and
[the recipe contract](setup-skill.md#stack-recipes).

1. **Inventory.** Read tracked paths, shebangs, manifests, lockfiles, modules, CI, and hook filters.
   Combine the recipes in a mixed repository. Check all Git files, except exclusions with evidence and
   the approval of the user: dependencies, generated files, templates, and wrong examples (R15).
2. **Prepare the machine.** Say which tools are missing and how to install them. Install them only in
   the setup and with the approval of the user. Keep the versions in the repository, so CI can rebuild
   them.
3. **Show the plan.** For each control: what exists, what changes, and why. Ask once.
4. **Configure.** Add the native rules, the hooks, the command, and the workflow. If `core.hooksPath` is
   set, `pre-commit install` refuses to work: keep the hooks folder of the repository and propose one
   line that starts `pre-commit run` there.
5. **Warn about old workflows** that do the same checks. Do not change them (R6).
6. **Propose `CODEOWNERS`** lines for the rules, the exclusions, `tools/verify_ai_factory/`, the command,
   and the workflow. The user activates the rule on GitHub. Without it, the setup gives consistency, not
   protection, because a PR can weaken its own checks (R5). Say this in the report.
7. **Prove**, and write the [control record](setup-skill.md#control-record).

An old error makes the check red (R3). The setup lists the old errors that it found before the user
decides, because the next PR can be red. It does not correct them (R27).

A false alarm gets the suppression of the tool itself, for the smallest line or file, with a written
reason (R4).

### Proof of the files read

"More than zero files" is not a proof: in a trial, a tool read 1 file of 42 and passed. For each tool,
`prove` must:

1. Build the list of expected files from Git and from the exclusions, without asking the tool.
2. Compare it with the real paths that the tool read, if the tool can list them. If it cannot, put a known
   wrong text in every expected file of a copy, and check that the tool reports each one.
3. Fail when a file is missing from the second list, also when other files were read. Test this with a case
   where the tool reads only a part.
4. Show each file that the tool skips by its own rule, such as the default list of gitleaks, with the
   reason. A symbolic link is checked at its target. A target outside Git is a visible gap.

### Configuration by technology

"Proven" means that the rules ran on our code in the trials, with the exceptions in the
[rules document](rules-to-config.md). It does not mean that the new skill works: step 4 and step 6 must
prove each control again.

| Technology | Blocks | State |
| --- | --- | --- |
| Every repository | gitleaks on all files, text and link hygiene, and the [two checks of our own](rules-to-config.md#our-own-tool): an executable script without a `set` line, a suppression without a reason | Proven |
| Python | Ruff in `pyproject.toml`, pytest in strict mode, ast-grep for `urlopen` without a time limit. [Base list](rules-to-config.md#block) and [full list](rules-to-config.md#python-and-bash-rules) | Proven. The ast-grep rule never ran as a hook: prove it |
| Bash | ShellCheck 0.12.0 at full severity, also for scripts without `.sh`. The dialect comes from the shebang. ast-grep for a download that goes directly to a shell. [Table](rules-to-config.md#bash) | Proven. The ast-grep rule never ran as a hook: prove it |
| Node.js and TypeScript | Oxlint, `tsc --noEmit`, Vitest, npm settings. [List](rules-to-config.md#nodejs-typescript-and-bun) and [limits](rules-to-config.md#applied-in-repository-a) | Proven. See the [gaps](#what-must-return-from-the-trials) |
| Terraform | `fmt`, `validate` in its own group, TFLint with the plugin of each cloud, 19 Checkov rules. [List](rules-to-config.md#terraform-rules) | Proven. No plan, apply, or credentials |
| GitHub Actions | actionlint, zizmor, a time limit for each job. [List](rules-to-config.md#github-actions-rules) | Proven |
| Markdown, JSON, YAML | `MD056`, lychee, `check-json`, `check-yaml -m`, 5 yamllint rules, own schemas. [List](rules-to-config.md#markdown-json-and-yaml-rules) | Proven |
| Dockerfile and Compose | hadolint and 16 Checkov checks. [List](rules-to-config.md#dockerfile-rules) | Proven on copies. Recipe missing |
| Java and Spring | `javac`, Error Prone, PMD, Find Security Bugs, ArchUnit. [List](rules-to-config.md#java-and-spring-rules) | **Not proven.** Recipe missing |
| Go | golangci-lint, `go mod tidy`, go-arch-lint. [List](rules-to-config.md#go-rules) | **Not proven.** Recipe missing |
| Bun | Nothing | Deferred (R7) |

All recipes except Bun are in the first release (R7). Context boundaries are a proposal for each
repository: a person must name them (R13).

If the repository contains a technology without a recipe, or a technology that appeared after the setup,
the command prints a visible warning. Kubernetes, Azure DevOps, and Makefiles have no recipe: the
generic YAML checks do not prove them. OpenTofu files (`.tofu`) have no recipe either: Terraform does not
read them, so a green `terraform validate` says nothing about them.

### Report only

A report shows weaker findings and never makes the check red. Each one has its own command, separate from
the blocking rules, in the group of its tool.

| Technology | What it reports | How |
| --- | --- | --- |
| Python | [These Ruff codes](rules-to-config.md#report-only-python-codes), and file length | `ruff check --exit-zero` with a separate configuration |
| Python | Unused code, with vulture at 60%. Useless `type: ignore`, with mypy `warn_unused_ignores` | Each tool, with its findings not blocking. The trials did not add them to the repositories |
| Bash | `SC2310`, `SC2311`, `SC2312`: a hidden failure | A second run of ShellCheck with these optional checks |
| Node.js | Unused code, with knip 6.59.0. `max-lines`, `max-lines-per-function`, `complexity`, and `no-unsafe-type-assertion`, with Oxlint | Each tool, with its findings not blocking |
| Node.js | Tests that depend on their order | A second run of Vitest with `--sequence.shuffle`. Show the seed. Only failed tests stay green |
| GitHub Actions | zizmor findings with low confidence | A second run without `--min-confidence` |
| Terraform | The Checkov rules that do not block | A second run with `--soft-fail` |
| Dockerfile | The [report list](rules-to-config.md#dockerfile-rules), without the rejected rules and the checks that need Docker | A second run of hadolint and Checkov |
| Markdown | `MD011`, `MD042`, `MD052`, `MD053` | A second run with a separate configuration |

For each report, prove two cases: a wrong example appears in the output and the exit code stays 0, and a
wrong configuration gives exit code 2. `--exit-zero` and `--soft-fail` must not hide a crash.

### Not proven recipes

For Java and Go, the setup:

1. Writes the configuration and marks it `not proven` in the record and in the report.
2. Does not run `prove` on it, and never reports it as verified.
3. Adds it to CI, where a build or tool error is red, as for the other groups. Say this to the user
   before the installation.
4. Lists the known false alarms and false passes of the rules document.

## Local verification

```mermaid
flowchart TD
    A["Agent"] --> W["verify-ai-factory.sh"]
    D["Developer"] --> W
    CI["GitHub Actions, one job for each group"] --> W
    W --> P["Python project verify_ai_factory"]
    P --> F["Fast: changed files"]
    P --> C["Complete: every group"]
    P --> O["One named group"]
```

| Command | What it does |
| --- | --- |
| `./verify-ai-factory.sh` | The same as `--complete` |
| `./verify-ai-factory.sh --fast` | The fast hooks on the files that differ from `HEAD`, also new files. Use it while you work |
| `./verify-ai-factory.sh --complete` | Every group, on all files, with the local changes |
| `./verify-ai-factory.sh --list` | The groups of this repository |
| `./verify-ai-factory.sh --only <group>` | One group |

| Group | Contents |
| --- | --- |
| `pre-commit` | All the fast hooks that the setup owns, on all files |
| `security` | gitleaks on all files, and Checkov |
| `terraform-validate` | `terraform validate` for each root, without a backend |
| `analysis` | Checks that need the installed project: types, context boundaries, Java and Go analysis |
| `tests` | The test commands of the repository, recorded in the setup |
| `build` | The build commands of the repository, if it has them |

The setup creates only the groups that apply. A check belongs to one group only.

| Exit code | Meaning |
| --- | --- |
| 0 | The requested checks finished, and none failed |
| 1 | The checks finished, and there is something to correct |
| 2 | The check could not finish: missing tool, wrong configuration, tool crash, or unknown group |

Rules for the implementation:

- After a failure, run the other checks too. If one check returns 2 and another 1, return 2.
- For each problem, print the group, file, line, rule, and how to correct it.
- [Report-only](#report-only) results are visible and do not change the exit code. A tool that **crashes**
  in a report is an error. In an earlier design, a wrong configuration and a killed process looked like a
  success.
- pre-commit hides the output of a hook that passes. Use `verbose: true` for the reports.
- A command can download the versions that the repository pins (R9). It never installs a tool on the
  machine. A missing tool is an error with instructions.
- Hooks and CI use the same versions.
- Give the list of files to a tool in a safe way: names can have spaces, accents, `[`, or a new line.
- A run with no file to check says "nothing to check". It does not print a green result for a tool that
  did not run.
- Tests and builds run on the real folder, because they need the installed dependencies. The other checks
  must not change files: compare the content of the files before and after, not only `git status`. A dirty
  file can change again with the same status.
- A hook starts also when its configuration, manifest, or lock file changes.

`terraform validate` uses a temporary `TF_DATA_DIR`, `init -backend=false`, and
`-lockfile=readonly`. Include folders that have only variables. A root without a lock file, or a private
module that CI cannot read, returns 2 with an explanation. Do not add a secret.

## One workflow per repository

```mermaid
flowchart TD
    PR["Pull request"] --> W["ai-factory.yml"]
    W --> P["pre-commit"]
    W --> S["security"]
    W --> V["terraform-validate"]
    W --> N["analysis"]
    W --> T["tests"]
    W --> B["build"]
    P & S & V & N & T & B --> G["AI Factory Gate"]
    G -->|Every job succeeded| OK["Green"]
    G -->|One job failed, was cancelled, or was skipped| KO["Red"]
```

Each job runs only `./verify-ai-factory.sh --only <group>`. Every PR runs all groups of the repository.
There is no selection by changed files, no split of one group in parts, and no comparison with the
base branch (R3, R11). The user improves the speed later, with the measured times.

Requirements:

- Triggers: `pull_request`, `push` on the default branch, and `workflow_dispatch`. No `paths` filter: a
  skipped workflow would leave a required check waiting forever.
- `permissions: {}` for the workflow, `contents: read` for the jobs, none for the gate.
- Each action has a full commit SHA. `actions/checkout` has `persist-credentials: false`.
- Each job has a time limit and uses `ubuntu-24.04`. A failed job does not stop the others.
- A new commit cancels the old run of the same PR, not the runs of the default branch.
- The gate has `if: ${{ always() }}`, needs every job, and is green only if there is at least one job
  and every result is `success`. GitHub counts a skipped job as a success, so the gate must check it.
  Test its expression on the computer with the results `failure`, `cancelled`, `skipped`, and no result.
  Another test compares the `needs` list with the list of groups.
- `gitleaks dir` reads the files in CI, because the gitleaks hook reads only staged changes.
- `check-merge-conflict` has `--assume-in-merge`.

GitHub does not require the gate for the merge now (D4). The user can activate it later: the name
`AI Factory Gate` must stay stable. In private repositories, each job costs at least one minute.

## Changes to the draft

| Draft | Change |
| --- | --- |
| Names `internal-ai-factory-gatekeeper`, `tools/ai_factory_gatekeeper/`, `controls.json`, `_pre-commit.yml` | `internal-ai-factory-creator`, `tools/verify_ai_factory/`, `ai-factory-setup.json`, `ai-factory.yml`. Also in `SKILL.md`, `agents/openai.yaml`, tests, and evaluations |
| Comparison with the base: `--base`, the `BASE` step, `fetch-depth: 0`, old and new findings, text such as "blocks only new errors" | Remove it, with its tests. Every blocking finding is red (R3) |
| No user command | Add the Bash entry point, the options, the groups, and the three exit codes |
| `setup-python` and `pip` with a list of hashes | Use `uv` and its lock file, locally and in CI. Keep the check of the hashes |
| Reading proof in each run | Move it to `prove` (R12) |
| `decisions.toml`: D4, L2, and L5 are open; L3 and L4 are absent | Mark all of them as decided on 2027-01-02. D4 is "not now" |
| L5 rules not active | Activate them |
| A refused difference returns 1 | Return 0, and show the recorded reason |
| No recipes for Dockerfile, Java, and Go. No separate group for Terraform validate | Add them. Java and Go are "not proven" |
| `[[report]]` has only a description, and nothing runs it | Run each [report](#report-only) |
| The lychee hook reads only files that are in Git, with one name for each line | Read also the new files, and accept every name |
| The proof skips symbolic links, and some files of gitleaks, without a message | Show them, as in [the proof](#proof-of-the-files-read) |
| `.tofu` files go to Terraform | Show a warning: not covered |
| An evaluation case names a private repository | Use an invented name |

Remove code that no longer has a use. Keep the texts of the recipes that explain why a rule is rejected.

`local-sync-repos` already leaves the pre-commit file alone (D40). Nothing to change there.

## What must return from the trials

The configuration of both trial branches and the lessons of both correction worktrees must return to
the skill (R24). "The same setup" means the final accepted selection, not the first version of the
branches (R21). The skill has generic templates. The exact values of a private repository stay in the
private notes (R20, R26).

### Already in the draft

yamllint, markdownlint, zizmor, lychee, actionlint, time limits of the workflows, Dependabot schema,
gitleaks, text hygiene, TFLint, Checkov with `CKV_PARSE_ERROR_FAIL=true` and
`CKV_IGNORE_HIDDEN_DIRECTORIES=false`, and the Oxlint rules. Verify each one in step 5.

### Gaps to fill

| Gap | What to add | Check |
| --- | --- | --- |
| npm settings | Template of `.npmrc` with `min-release-age=3`, `strict-allow-scripts=true`, and `engine-strict=true`. Template of `engines` with Node.js `^26.15.1` and npm `>=11.21.3`. Ask before raising a version | An old npm fails |
| Install scripts | `allowScripts` in the format of the pinned npm. Each repository approves its own packages and versions. The skill contains no approved package | A package without approval stops the install. The checks install with `npm ci --ignore-scripts`, as the draft does |
| Vitest | `expect.requireAssertions: true` | A test without an assertion fails |
| TypeScript | `noFallthroughCasesInSwitch`. Include scripts, tests, and configuration files. A root `tsconfig.json` with `files: []` and references, if the project is in a subfolder | A type error in a test fails |
| TypeScript boundaries | [Template](#templates-for-the-boundaries) for dependency-cruiser 18.9.1 with TypeScript 7.1.2 or later. Version 7.0.2 reads 0 modules and passes | One wrong case for each rule of the template. The modules read are the expected ones |
| Python boundaries | [Template](#templates-for-the-boundaries) for import-linter 2.18 | One wrong case for each contract type. The modules read are the expected ones |
| Hooks for Node.js | Oxlint and `tsc` start also when `package.json`, `package-lock.json`, `tsconfig.json`, or the Oxlint configuration changes | A change of only one of these files starts the hook |
| Vendor code | Propose the exclusion of copied code for each tool, such as a `vendor/` folder, with evidence | The excluded folder is in the record with its reason |
| Own schemas | A hook of check-jsonschema for each schema of the repository. A change of the schema or of the data starts it | A wrong field fails |
| Dockerfile, Java and Spring, Go | The recipes of the [rules document](rules-to-config.md#dockerfile-rules) | Dockerfile proven. Java and Go: the files are valid, and the state is "not proven" |
| Terraform validate | A separate group, out of the commit | A wrong reference fails |
| knip 6.59.0 | Report only | An unused export is visible and does not block |

### Templates for the boundaries

The setup proposes them, and a person names the contexts (R13). Both trial files have real names, so write
the templates with invented ones.

**dependency-cruiser.** The trial file has these rules, and the template needs all of them:

1. No cycle between files.
2. The domain folder imports only itself and the libraries on its list. Its tests are excluded.
3. Shared parts do not import a page.
4. Production code does not import test data.
5. A file outside the declared areas fails in three cases: when it imports, when another file imports it,
   and when it has no links. Three rules are necessary, because one rule does not find all the cases.

Keep also the options: `tsPreCompilationDeps: true`, so that imports of types count; `tsConfig`;
`doNotFollow` for `node_modules`; and `enhancedResolveOptions` with the extensions, `exportsFields`, and
`conditionNames` of the trial file.

**import-linter.** The setup chooses the contract from the structure of the repository:

| Contract | Use |
| --- | --- |
| `layers` with `exhaustive = True` | Ordered layers. A new package that nobody declared fails |
| `independence` | Packages that must not know each other |
| `forbidden` | A shared core that must not know the packages that use it |
| `protected` | Internal modules that only the public entry can import |

Only `layers` finds a new package. With the other three, `prove` compares the list of packages with the
folders on disk. Start the hook with `env PYTHONPATH=. lint-imports --no-cache`, also when only
`.importlinter` changes.

### Intentionally not included

These rules were in the first trial version, and the final selection rejected them. They are not gaps:

- Ruff `ANN001`, `ANN002`, `ANN003`, `ANN201`, `B904`, `B905`, `ERA001`, `N999`, `PLC0414`, `PT015`,
  `PT017`, `S102`, and `S108`: style, noise, or false alarms.
- Ruff `ASYNC210`, `ASYNC220`, `ASYNC230`, `ASYNC251`, `BLE001`, and `PT011`: they do not block, because
  they also find correct code. They stay in the [report](#report-only).
- ShellCheck `require-double-brackets` (`SC2292`): style. `deprecate-which` stays.
- The hooks `check-ast`, `debug-statements`, `detect-private-key`, and `detect-aws-credentials`: Ruff and
  gitleaks cover them. Prove this with one wrong example for each.

### Corrections guide

The second pair of worktrees corrects product code. The setup never copies that code (R27). Put the
lessons in `references/corrections.md` of the skill, each with a wrong and a right example with invented
names. Use the guide only when the user asks for corrections.

| Lesson | Right form |
| --- | --- |
| A numeric ID with an initial zero in YAML | Put it in quotes, also in the generator that writes the file |
| A command or an HTTP request without a time limit | Add a limit and stop the whole process group, also with `SIGKILL`. Test it with a command that ignores the first signal. Ask the owner for the limit |
| Python shared through `sys.path` | Make a real package. The caller sets `PYTHONPATH`. Remove the `E402` exceptions |
| `any`, or `new Map()` without types | Write the types. Import the real type, do not read it with `Reflect.get` |
| Production code that imports test data or its types | Move the type to the production code |
| A test that repeats a list of the product | Read the real list |
| A rule that is wrong in one place | One exception in that place, with a reason. Example: the only module that can start processes |
| A test that fails only sometimes | Wait for the real event. Do not add a longer sleep. If it tests a watcher, it must fail without the watcher |
| A test that checks only that something fails | Check the text of the error, so that another error does not pass |
| A type check that always says yes, written to satisfy the compiler | Check the real fields, and refuse wrong data |
| Numbers sorted as text | Give a comparison function |
| API calls that must go one after the other | Keep the order, with a written exception for `no-await-in-loop` |
| A file that a manifest does not list | Correct the manifest. The correction of the test that hid it is separate |
| Shared Python used by CI actions | Test the real start file of each action. Clear the inherited `PYTHONPATH` in the test, and check which `python3` has the packages |
| A generator whose output was corrected by hand | Run it offline and compare. Keep the exceptions, the empty groups, and the order. The unchanged parts must be identical |
| A new time limit on a check that runs after a publication | Write how to repeat only the check. Never publish two times |

For each correction: show the plan, prove the error before, prove the result after, run all tests, and
compare the real output before and after. A correction that changes the behavior is a different request.

## Save the trial work

The four worktrees are two for each private repository: one with the configuration, one with the
corrections. Most of the corrections are not in any commit, so this step comes before everything else.
The private notes have the paths.

Save each worktree in `tmp/ai-factory-private/<branch>/` of the **main folder** of its repository, not
inside the worktree. First run `git check-ignore` on that path: it must be ignored. If it is not, stop.

Run this procedure for each worktree. It saves the commits, the changes, and the new files, restores them
in a separate folder, and compares the content, type, and name of every file. It was tried on 2027-01-02
on an invented repository. It also stopped when a file was left out on purpose. `staged.patch` keeps the
staged version of a file that changed again later.

```bash
#!/usr/bin/env bash
# Usage: save.sh <worktree> <new output folder>
set -euo pipefail
umask 077
wt=$(cd "$1" && pwd)
mkdir -p "$(dirname "$2")"
mkdir "$2"
out=$(cd "$2" && pwd)

# Write one line for each file that exists: content, type, and name.
manifest() {
  git -C "$1" ls-files --cached --others --exclude-standard -z > "$out/names"
  while IFS= read -r -d '' name; do
    file=$1/$name
    if [[ -L $file ]]; then
      kind="link"
      hash=$(readlink "$file" | git hash-object --stdin)
    elif [[ -f $file ]]; then
      kind="file"
      if [[ -x $file ]]; then kind="executable"; fi
      hash=$(git hash-object --no-filters -- "$file")
    elif [[ -e $file ]]; then
      echo "not a normal file: $name" >&2
      exit 1
    else
      continue
    fi
    printf '%s %s %q\n' "$hash" "$kind" "$name"
  done < "$out/names" | sort > "$2"
  rm "$out/names"
}

branch=$(git -C "$wt" branch --show-current)
git -C "$wt" rev-parse HEAD > "$out/head.txt"
git -C "$wt" status --porcelain=v1 --untracked-files=all > "$out/status.txt"
manifest "$wt" "$out/files.txt"
git -C "$wt" bundle create --quiet "$out/branch.bundle" "$branch"
git -C "$wt" diff --binary --full-index HEAD > "$out/changes.patch"
git -C "$wt" diff --cached --binary --full-index HEAD > "$out/staged.patch"
git -C "$wt" ls-files --others --exclude-standard -z > "$out/untracked.list"
if [[ -s $out/untracked.list ]]; then
  tar -C "$wt" --null -T "$out/untracked.list" -czf "$out/untracked.tar.gz"
fi

git clone --quiet --branch "$branch" "$out/branch.bundle" "$out/check"
git -C "$out/check" rev-parse HEAD > "$out/restored-head.txt"
cmp "$out/head.txt" "$out/restored-head.txt"
if [[ -s $out/staged.patch ]]; then
  git -C "$out/check" apply --cached --check --binary "$out/staged.patch"
fi
if [[ -s $out/changes.patch ]]; then
  git -C "$out/check" apply --binary "$out/changes.patch"
fi
if [[ -f $out/untracked.tar.gz ]]; then
  tar -C "$out/check" -xzf "$out/untracked.tar.gz"
fi
manifest "$out/check" "$out/restored.txt"
[[ -s $out/files.txt ]]
cmp "$out/files.txt" "$out/restored.txt"
rm -rf "$out/check"
echo "saved and restored: $branch"
```

If a command stops with an error, the copy is not valid. Keep the worktree, and do not continue.

The procedure does not save ignored files. List them with `git status --ignored --short`, and ask the user
if one is not a cache or an installed package. Do not open files that can contain secrets.

## Compare the skill with the trials

Do not run the skill on the private repositories. Compare the files:

1. List every changed and new file of the two configuration worktrees, committed or not.
2. For each setting, hook, version, option, filter, and exclusion, find the line of the skill that
   produces it.
3. For each correction of the other two worktrees, find the lesson in the corrections guide.
4. Write one line for each item in `tmp/ai-factory-creator/comparison.md`:

| Result | Meaning | What to do |
| --- | --- | --- |
| Same | The skill writes the same setting | Nothing |
| Stronger | The skill checks more | Write what it adds |
| Value of the repository | The skill asks for it or finds it there | Write the question or the detection rule |
| Intentionally different | The final selection rejected or changed it | Write the decision |
| Missing | The skill does not have it, and there is no reason | Add it to the skill. The step is not done |

The comparison contains private values, so it stays in `tmp/`. A second reviewer repeats it from the
trial files to the skill, and not only from the skill to the trial files.

## Trial PR

Only in this repository, and only after the user says "yes" (R19).

Before you start, the clean documents and the skill must be in `ai-factory-alpha-version`, with a commit
and a push that the user asked for. Until then, the remote branch still has the old text.

1. Create a trial branch from `ai-factory-alpha-version`, and use that branch as the base of the PR, not
   `main`. So the PR shows only the trial. Read all its commits and its full diff before the push.
2. Install the setup with the skill. Do not correct existing code (R27), and do not touch the protected
   skills. For an old error, add a temporary exclusion with the reason "trial only". If a group does not
   exist in this repository, add a small invented example for it.
3. Open a draft PR. Write in the title that nobody must merge it.
4. Check the cases of the table one at a time. Record the address and the result of each run.
5. Compare each group with the local result on the commit that the job prints. In a PR, GitHub checks a
   merge commit, not the last commit of the branch.
6. Record the duration of each job. Close the PR without a merge, then delete the trial branch.

| Case | Expected result |
| --- | --- |
| Everything is correct | `AI Factory Gate` is green |
| A deliberate error, one for each group | The gate is red. The message names the file and the rule. The other jobs finish |
| A job skipped with a temporary `if: false` | The gate is red |
| The whole run cancelled by hand | The gate is not green |
| A new commit during a run | The old run is cancelled. The new one gives the result |

For the `security` group, use an invented Terraform file with a network open to everyone. It must be
valid and have its lock file, so that only the security rule fails. Never push a text
that looks like a real key: prove that error only in a local copy.

The results of the old workflows do not count in this trial. The trial does not test the `push` on `main`:
it starts to work only after the merge.

## Close the trial branches

Conditions, all necessary (R23, R24):

- Step 2 printed `saved and restored` for each worktree.
- The comparison has no "missing" line, and a second reviewer repeated it.
- The worktrees did not change after the comparison. Run the save procedure again in a new folder,
  `<branch>-final`, immediately before the deletion. Its `files.txt`, `head.txt`, and `staged.patch` must
  be identical to the first ones (`cmp`). If they are not, repeat the comparison.
- The user saw the comparison and said the last "yes". Earlier answers do not count as this "yes".

Then, for each of the two repositories:

1. Delete the remote branch `anti-slop-checks` only if it still has the commit written in the private notes:
   `git push --force-with-lease=anti-slop-checks:<commit> origin :anti-slop-checks`. This form rewrites
   nothing. It deletes, and it stops if another person added work. If it stops, ask the user. The other
   branch was never pushed.
2. Remove only the two trial worktrees, with `git worktree remove`. Git asks for `--force` when there are
   uncommitted changes: use it only on these exact paths.
3. Delete each local branch only if it still has the commit in its saved `head.txt`:
   `git update-ref -d refs/heads/<branch> <commit>`. If it stops, ask the user.
4. Do not touch the other worktrees and branches, or the open PR that the private notes name.
5. Check the result with `git worktree list`, `git branch --list 'anti-slop-*'`, and `git ls-remote`.

The deletion does not correct the defects in the product code. Before the "yes", remind the user that the
corrections exist only in those worktrees and in the private copies.

## Security

These rules apply to the skill, the installed files, and this documentation.

**Data.** This repository is public.

- No secret, account ID, private repository name, private path, or private defect in Git, in a PR, or in a
  CI log. Use invented names in templates, tests, and examples.
- Private copies, notes, and comparisons stay in an ignored `tmp/` folder. They have no backup.
- Before each commit or push, run `gitleaks dir` on the skill and on the documents. Also search the
  added lines and the final files for the private words listed in the private notes. Here the removed lines
  contain them, because the cleaning removes them: do not print those lines. The gitleaks hook is not enough: it reads only
  staged changes, and it does not know private names.
- An earlier version of these documents, already pushed, contains private names and defects. Removing them
  from the files does not remove them from the history. Do not force-push. Correct the private
  defects soon. A squash merge keeps the old text out of `main`, but GitHub can still show the old commits.
- The logs of this repository are public. Before a push, check that no command prints a private value.

**Downloads.**

- Pin each tool, action, and hook: an exact version, and a commit SHA or a hash where the format allows it.
- No installer from a moving branch, no `latest`, and no download that goes directly to a shell. lychee comes
  from the package `lychee-bin` 0.24.2 for this reason.
- The command never installs a tool on the machine and never uses `sudo`.
- `min-release-age` protects only when a person adds or updates a package. `npm ci` does not check it.

**CI.** A PR contains code that nobody has checked yet.

- Use `pull_request`, never `pull_request_target`. No secret, no cloud identity, and a token that only reads.
- Put GitHub values in environment variables, never directly inside a `run` script.
- The jobs write nothing to the repository, and a PR cannot save a cache that the default branch uses.

**Cloud and external systems.**

- No `terraform plan` or `apply`, no deployment, no cloud credentials, and no Docker service.
- Before recording a test, build, or install command, read what it starts, also through other scripts. It
  must not deploy, publish, or change an external system. Infrastructure tests, such as Go tests that call
  `terraform apply`, must stay out. If you are not sure, leave the command out and ask.
- The command removes the cloud and GitHub credentials from the environment of the tools that it starts, such
  as `AWS_*`, `ARM_*`, `AZURE_*`, `GOOGLE_*`, `GH_TOKEN`, and `GITHUB_TOKEN`. It also sends the saved logins to
  an empty temporary folder: `AWS_CONFIG_FILE`, `AWS_SHARED_CREDENTIALS_FILE`, `AZURE_CONFIG_DIR`,
  `CLOUDSDK_CONFIG`, `GH_CONFIG_DIR`, and `KUBECONFIG`, with `AWS_EC2_METADATA_DISABLED=true`.
- This reduces the risk, but it is not a complete isolation. The tests of a repository run its code with the
  rights of the user, and that code can read other files. So a person must read each recorded command.
- Install packages without their install scripts, unless the repository approved that package.
- No tool sends code or results to an external service. Do not configure platform keys for Checkov or
  other tools.

**Changes to a repository.**

- Show each change and ask before replacing an existing file. Write only inside the repository. Refuse a
  path that leaves it, also through a symbolic link.
- Do not change GitHub settings, rulesets, or `CODEOWNERS` rules. Only propose them.

**What this setup does not give.** A green gate does not prove that the code is safe. A PR can change the
rules, the command, or the workflow that check it. Only the review of the owners, activated on GitHub,
protects them.

## Acceptance criteria

Local use, on copies of this repository:

- [ ] `audit` writes nothing. `apply` two times: the second one changes no byte.
- [ ] `prove` is red for each wrong example of a blocking rule, and green for each valid one.
- [ ] `prove` finds a file that a tool does not read, also when the tool reads the other files.
- [ ] Each report shows its wrong example with exit code 0, and a broken report gives exit code 2.
- [ ] `--fast`, `--complete`, `--list`, and `--only` work, also from another folder.
- [ ] Exit code 1 for a finding. Exit code 2 for a missing tool, a wrong configuration, a stopped process,
      and an unknown group.
- [ ] A new file that is not in Git yet is checked.
- [ ] File names with spaces, accents, and `[` are checked.
- [ ] An old error is red. A suppression with a reason passes, and without a reason fails.
- [ ] The setup works after you remove the skill and block access to this repository.
- [ ] Old hooks stay and the new command does not run them. Put a false `validate-code.sh` that fails in a copy:
      the new command must still pass.
- [ ] A tool started by the command does not receive a false cloud credential, set for the test in a variable
      and in a saved login.
- [ ] A refused change keeps its reason after an update.
- [ ] A mixed repository and a repository without Python work, tried with small invented examples in
      this repository.
- [ ] The workflow passes actionlint and zizmor, and its gate needs every group.
- [ ] Java and Go are marked "not proven" everywhere.
- [ ] The time of `--fast` and `--complete`, first run and second run, is recorded.

Delivery:

- [ ] The comparison has no "missing" line.
- [ ] All security checks pass on the full diff.
- [ ] The trial PR gave the expected results and is closed.
- [ ] The user received the remaining risks, and decides the commit, the push, and the merge.

## Risks that remain

| Risk | What to do |
| --- | --- |
| Private details are in the public history | Correct the private defects soon. A squash merge keeps them only out of `main` |
| The private copies and the draft are only on one computer | The user can copy them to a private place |
| Installing the setup makes PRs red because of old errors | Show the list before the installation. Plan the corrections |
| Java and Go can have false alarms and false passes | Prove them on the first real project before trusting them |
| A PR can weaken its own checks | Activate the review of the owners on GitHub |
| A complete run can be slow, because every PR runs every group | Measure, then improve |

## Decision log

### Final answers, 2027-01-02

These answers replace earlier ones where they differ.

| Answer | Decision |
| --- | --- |
| R1, R2 | Write the skill after the analysis, in this branch, from the draft |
| R3, R10 | No comparison between old and new errors. CI finds all the errors and turns red. GitHub does not require it for the merge now |
| R4 | A false alarm gets the suppression of the tool, with a reason |
| R5, R6 | Propose `CODEOWNERS`. Only warn about old workflows |
| R7 | Release all recipes together, except Bun |
| R8 | One line in `AGENTS.local.md` |
| R9 | The command can download pinned versions, and never installs tools on the machine |
| R11 | One workflow, one job for each group, all groups in every PR |
| R12 | The proof that each tool read every file runs only in `prove`. Two checks are always active |
| R13 | The lists for Dockerfile, Java and Spring, Go, and the full Python and Bash list are accepted |
| R14 | `ai-factory-setup.json` records version, exclusions, and refusals |
| R15 | Check all Git files, except approved exclusions |
| R16 | The new setup stands alone. The user removes the old one |
| R17 | Java and Go: configuration only, not proven |
| R18, R19 | One trial PR in this repository, then close it |
| R20, R26 | Generic templates in the skill. Private copies in the `tmp/` folder of each repository |
| R21, R24 | Everything from the trials returns to the skill, verified and organized. Each difference has a reason |
| R22 | Old hooks stay in the same file, and the new command ignores them. `terraform_docs` generates text and is not a check |
| R23 | Delete the trial branches only after the copy, the comparison, and a last "yes" |
| R25 | No private details in the public documents |
| R27 | Corrections of product code are a separate request, with proof that the behavior does not change |

### Earlier answers

| Question | Outcome | State |
| --- | --- | --- |
| Q1 | Complete Python and Bash on a copy first | Replaced by R7 and by the [steps](#execution-steps) |
| Q2 | Keep equivalent configurations | Valid |
| Q3 | Independent CI. The user removes the old one | Valid |
| Q4 | Show uncertain errors as new | Replaced by R3: no comparison |
| Q5 | One block at a time, with cheaper agents for separate checks | Valid, for the executor to organize |
| Q6 | Each repository owns its installation. No central workflow | Valid |
| Q7 | Parallel jobs, simple orchestration | Valid |
| Q8 | Select the checks by impact | Replaced by R11: all groups |
| Q9 | Include tests and builds. No deployment, plan, or apply | Valid |
| Q10 | One final gate with useful messages | Valid |
| Q11 | pre-commit is one of the parallel jobs in one workflow | Valid |
| Q12 | Correct a partial hook at its source | Valid |
| Q13 | The same checks locally and in CI, with a small wrapper over Python | Valid |
| Q14 | Updates with audit, apply, and prove | Valid |
| Q15, Q20 | Terraform validate is a separate group, out of the commit | Valid |
| Q16 | Fast checks in the hooks, slow checks in groups | Valid |
| Q17 | A fast answer and a complete one, with the local changes | Valid |
| Q18, Q19 | Complete by default. List and run single groups | Valid |
| Q21 | A missing tool is an error with instructions | Valid, and refined by R9 |
| Q22 | Names of the skill, project, and command | Valid |

## Evidence

| Work | What was proven | What was not |
| --- | --- | --- |
| Draft of the skill | 85 setup tests passed on copies of this repository. A second apply changed no byte | The new name, the command, and the workflow |
| Python, Bash, Node.js, Terraform, Actions, text formats | The rules ran on real code, almost all with a wrong and a valid case | Hosted CI. Seven report-only Python codes have no wrong case, and the ast-grep rules never ran as hooks |
| Dockerfile | 100 of 102 example files gave the expected result | An installed setup |
| Java and Spring, Go | The tools ran on examples. A review found false alarms and false passes | Real projects |
| CI design | A local simulation of an earlier design passed 10 groups | The single workflow on GitHub |
| Comparison of old and new errors | A prototype, with two known errors | Not used in this version (R3) |

## Prompt for the executor

> Build the skill `internal-ai-factory-creator` in the repository `cloud-strategy.github`, branch
> `ai-factory-alpha-version`. Read `creator-plan.md` in
> `docs/domains/breaking/subdomains/ai-factory/specs/ai-factory-roadmap/`, then
> `tmp/ai-factory-creator/private-notes.md`. Follow the execution steps in order. A step is done only
> when its check passes. The decisions are closed: do not reopen them. Save the trial work before
> anything else. Never write private names, paths, or defects in Git: the repository is public. Try the
> skill only on this repository. Ask the user before each commit, push, PR, and deletion. At the end,
> report what is proven, what is not, and the remaining risks.

## Related documents

- [Current work](../../NOW.md)
- [Roadmap and decisions](spec.md#decisions)
- [Setup details and recipe contract](setup-skill.md)
- [Rules, limits, and trial lessons](rules-to-config.md)
- [Control families](../../guides/anti-slop-stack.md)
