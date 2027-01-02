---
status: accepted
---

# AI Factory Creator — setup and verification plan

**Decision snapshot, 2027-01-02.** The user confirmed the plan and named the skill
`internal-ai-factory-creator`. The Python and Bash pilot runs on copies.
The final skill, verification package and workflow still need to ship.
Start with [the evidence](#evidence-and-open-work) when resuming implementation.

- [Architecture](#architecture) and [repository updates](#setup-and-updates)
- [Setup procedure](#setup-procedure) and [configuration by technology](#configuration-by-technology)
- [Local commands](#local-verification) and [CI](#one-workflow-per-repository)
- [Decision log Q1–Q22](#decision-log)
- [Delivery sequence](#delivery-sequence) and [review material](#review-material)

## Architecture

The skill installs a self-contained verification project in each repository.
Removing the skill or losing access to the repository that supplied it must
leave local checks and CI operational. Each repository owns its versions,
native tool rules, scripts, hooks and workflow. No central workflow runs them.

```mermaid
flowchart TD
    S["internal-ai-factory-creator"] -->|Setup or update| A
    S -->|Setup or update| B
    S -->|Setup or update| C
    subgraph A["FinOps"]
        A1["Local rules, hooks, verifier and CI"]
    end
    subgraph B["eng-aws"]
        B1["Local rules, hooks, verifier and CI"]
    end
    subgraph C["Java repository"]
        C1["Local rules, hooks, verifier and CI"]
    end
```

| Component | Responsibility |
| --- | --- |
| `internal-ai-factory-creator` | Select, install and prove applicable controls. Repeat setup for updates. |
| `verify-ai-factory` | Python project. Select checks, execute native tools, compare findings and report results. |
| `verify_ai_factory` | Importable Python package. The proposed location is `tools/verify_ai_factory/`. |
| `./verify-ai-factory.sh` | Thin Bash entry point. Locate the project, forward arguments and preserve the exit code. |
| `.github/workflows/ai-factory.yml` | Schedule independent jobs and collect their results in `AI Factory Gate`. |
| Native configuration | Keep the rules in files such as `pyproject.toml`, `.shellcheckrc` and `.tflint.hcl`. |

The historical pilot used `./verify.sh` and delegated to `validate-code.sh`.
The original skill name was `internal-ai-factory-gatekeeper`. These names
identify earlier evidence only. Reuse tested parts of `tools/validate_code/`
where suitable. The new Bash wrapper must delegate verification logic to Python.

## Setup and updates

```mermaid
flowchart TD
    A["Read-only audit"] --> B{"What is already covered?"}
    B -->|Equivalent| C["Keep existing configuration"]
    B -->|Missing standard control| D["Apply missing pieces"]
    B -->|Conflict or repository-specific rule| E["Show evidence and request a decision"]
    E -->|Approved| D
    E -->|Pending| F["Keep files and report open differences"]
    C --> G["Prove active controls"]
    D --> G
    G --> H["Repeat apply and check for zero file changes"]
```

1. **Audit** inventories tracked files, tool versions, native rules, actual hook
   coverage and CI behavior. Separate common controls, technology-specific
   recipes and repository-specific recommendations.
2. **Apply** adds missing standard controls for the detected stack. Preserve
   equivalent configurations and show the evidence for differences. Wait for
   approval before changing conflicting settings or adding custom rules.
3. **Prove** runs a valid example and a deliberately invalid example for each
   active control. Check every expected file through native file lists or
   controlled invalid inputs. Verify that a second apply leaves bytes unchanged.
   Outstanding differences remain visible even after an unchanged run.

## Setup procedure

The skill prepares a machine and a repository separately. Follow
[the seven control families](setup-skill.md#coverage-by-family) and
[the recipe contract](setup-skill.md#stack-recipes) for each applicable stack.

1. **Inventory before writing.** Read tracked paths, shebangs, manifests,
   lockfiles, modules, CI jobs, native settings, exclusions and hook filters.
   Combine recipes in mixed repositories. Inspect each module and distinguish
   owned code from dependencies, generated files, templates and intentional
   invalid fixtures. Record why any expected input is excluded.
2. **Assess all seven families.** Install and prove static checks, test runners
   and templates, and feedback through local checks and CI. Report code structure
   problems, runtime gaps and risks that warrant formal methods. Leave product
   tests requiring domain knowledge and agent judgment to their owners. Explain
   inapplicable families. Setup does not rewrite other skills or refactor code.
3. **Prepare the machine.** During setup, identify missing runtimes, pre-commit
   and tool prerequisites. Install required tools for the selected recipes.
   Keep version choices, rules and hook definitions in the repository. CI must
   be able to recreate the environment without the developer's machine.
4. **Plan changes per control.** Show the existing and expected rule, version,
   affected paths, proposed file change and reason. Keep a working equivalent.
   Add missing standard pieces. Present conflicts, context boundaries, minimum
   versions and custom exceptions for approval. Keep pending choices inactive.
5. **Configure native tools first.** Apply the approved selection below.
   Assign fast checks to the repository's `.pre-commit-config.yaml` and install
   local hooks. Trigger hooks on relevant files and configuration changes.
   Install the Python project, wrapper and independent workflow described in
   [architecture](#architecture). Preserve legacy workflows during migration.
6. **Prove the installation.** For each control, capture the version, command,
   inputs, expected and actual results for a failing and a passing example,
   owner, blocking status and remaining judgment in the
   [control record](setup-skill.md#control-record). Test mixed stacks as well
   as individual recipes. Check repeatability, missing dependencies and parity
   between complete mode and the combined CI jobs.

### Configuration by technology

This inventory covers D25, D32, D37–D42 and the deferred technologies.
File names are discovery examples. Preserve equivalent native layouts.
The linked catalog sections contain individual rule IDs, rejected rules and
test evidence. A proposed recipe must stay inactive until its selection is
accepted. A catalog entry alone does not establish a working installation.

| Technology and detection | Native configuration and expected checks | Decision and evidence |
| --- | --- | --- |
| Common to every repository | Check secrets with gitleaks, inspect workflow coverage and compare expected inputs with those read. D30 starts with missing coverage, executable scripts without a `set` line and unexplained suppressions. | [Custom checks](rules-to-config.md#our-own-tool) and [D30](spec.md#decisions). Coverage proof remains open. |
| Python, `.py` and Python manifests | Configure Ruff in `pyproject.toml` and pytest in the existing pytest configuration. Cover owned scripts, tests and internal skills. See the worked example below. | [Base selection](rules-to-config.md#block) accepted. [Expanded Python and Bash rules](rules-to-config.md#python-and-bash-rules-proposed) pending. |
| Bash, `.sh` and extensionless shell scripts | Inspect shebangs and Git hooks. Use ShellCheck at full default severity, including SC2337. Keep settings in native configuration such as `.shellcheckrc`. Use Python tests to invoke scripts. | [Bash](rules-to-config.md#bash) baseline accepted. Bats was an earlier proposal. |
| JavaScript and Node.js, `package.json` and package manager lockfiles | Inspect package scripts, Oxlint and test configuration. Cover owned source and tests. For Vitest require assertions. For npm inspect `min-release-age` and `strict-allow-scripts`. Preserve the existing package manager. | [D32 selection](rules-to-config.md#nodejs-typescript-and-bun). Check applicability of the FinOps install-script choices in each repository. |
| TypeScript, `.ts`, `.tsx` and `tsconfig.json` | Include tests in TypeScript projects. Check `tsc --noEmit`, `noFallthroughCasesInSwitch` and Oxlint rules including `typescript/return-await` in try/catch. Keep knip advisory. | [FinOps trial and limitations](rules-to-config.md#applied-in-finops). |
| Bun, `bun.lock`, `bun.lockb` or declared Bun runtime | Inspect Bun scripts and test settings. Use `bun test` and check focused or skipped tests. Apply applicable JS and TS controls. | [D32 examples](rules-to-config.md#nodejs-typescript-and-bun). Real-project validation deferred. Bun does not block the first release. |
| Terraform, `.tf` files and module roots | Configure formatting, separate backend-free validation, `.tflint.hcl` with relevant AWS, Azure or Google Cloud plugins and the 19 selected Checkov rules. Report other Checkov findings. Put variable type before description. | [D39 rules and exact IDs](rules-to-config.md#terraform-rules-proposed). No cloud credentials, plan or apply. |
| GitHub Actions, workflow YAML and action metadata | Run actionlint on workflows. Configure zizmor with medium confidence and strict collection, excluding `self-repository`. Report low-confidence findings separately. Check job timeouts with check-jsonschema. | [D38 rule set](rules-to-config.md#github-actions-rules-proposed). Check coverage of composite actions separately. |
| Markdown, `.md` | Configure markdownlint-cli2 MD056 and lychee for local files and headings. Keep style advisory. | [D42 selection](rules-to-config.md#markdown-json-and-yaml-rules-proposed). |
| JSON, `.json` | Use `check-json` for syntax and duplicate keys. Apply check-jsonschema for matching repository schemas. Identify templates before parsing. | [D42 selection](rules-to-config.md#markdown-json-and-yaml-rules-proposed). |
| YAML, `.yaml` and `.yml` | Use `check-yaml -m`, applicable schemas including Dependabot, and yamllint rules for duplicate keys, octal values, quoted strings, anchors and truthy values. | [D42 exact YAML settings](rules-to-config.md#markdown-json-and-yaml-rules-proposed). |
| Dockerfile and named variants | Distinguish templates from ordinary Dockerfiles. Evaluate Hadolint including shell checks and the proposed 16 Checkov checks. Record known limitations. | [L2 proposal](rules-to-config.md#dockerfile-rules-proposed). Blocking list pending. |
| Java, `pom.xml`, Gradle builds and wrappers | Inspect Maven or Gradle module configuration, compiler warnings, PMD rulesets, JUnit and build tasks. Prefer the project wrapper for Maven verify or Gradle check. Account for processing errors and skipped modules. | [L3 Java candidates](rules-to-config.md#java-and-spring). Final rules and real build proof pending. |
| Spring and Spring Boot, dependencies and application classes | Evaluate ArchUnit boundaries and field injection, validation annotations, transaction scope and startup tests. Keep design judgments with the reviewer. | [L3 Spring candidates](rules-to-config.md#java-and-spring). Require project evidence for custom boundaries. |
| Go, `go.mod`, `go.work` and `.go` files | Inspect the effective golangci-lint configuration, gofmt, goimports, errcheck, errorlint, module metadata and suppressions. Verify package coverage. Keep dx/infra static only. | [L4 candidates](rules-to-config.md#go). Final rules and proof pending. |

### Deferred technologies

D25 also names Kubernetes manifests, Azure DevOps pipelines and Makefiles.
Record their presence during audit. Their dedicated rules, files to generate,
versions and proof cases remain unspecified. Generic YAML checks alone cannot
prove Kubernetes or Azure DevOps behavior. Do not mark these recipes as installed.

### Worked example for Python and Bash

On a copy of this repository, compare the effective Ruff selection with the
[blocking list](rules-to-config.md#block). For example, check E722, S110,
S112 and PLW1510. Resolve the [RUF100 and E402 conflict](rules-to-config.md#applied-here)
before enabling RUF100. Preserve the repository's target Python version and
justified exclusions. Do not copy its path filters into unrelated projects.

For a repository using `pytest.ini`, the accepted settings are:

```ini
[pytest]
strict_config = true
strict_markers = true
strict_xfail = true
empty_parameter_set_mark = fail_at_collect
```

Merge missing keys into the existing section. Preserve discovery paths and
options. An unknown marker must fail, and a registered marker must pass.
Check ShellCheck coverage of the four extensionless Git hooks as well as
ordinary scripts. Reproduce one old finding, one new finding and one missing
input. An unchanged second apply with unresolved differences is still incomplete.

## Local verification

```mermaid
flowchart TD
    A["Local agent"] --> W["verify-ai-factory.sh"]
    D["Developer"] --> W
    CI["GitHub Actions jobs"] --> W
    W --> P["verify-ai-factory Python project"]
    P --> F["Fast checks on affected inputs"]
    P --> C["Complete verification"]
    P --> O["One named group"]
    F --> R["Shared checks and diagnostics"]
    C --> R
    O --> R
```

| Command | Expected result |
| --- | --- |
| `./verify-ai-factory.sh` | Same as `--complete`. Use before reporting completion. |
| `./verify-ai-factory.sh --fast` | Fast checks on changed inputs, including applicable new-finding checks. |
| `./verify-ai-factory.sh --complete` | All applicable checks, including uncommitted changes, coverage, tests and builds. |
| `./verify-ai-factory.sh --list` | List the groups available in this repository. |
| `./verify-ai-factory.sh --only pre-commit` | Run the complete fast hook group. |
| `./verify-ai-factory.sh --only terraform-validate` | Validate applicable Terraform configurations separately. |
| `./verify-ai-factory.sh --only tests` | Rerun tests while fixing a failure. |

Example instruction for an agent after installation:

> Run `./verify-ai-factory.sh --fast` while editing. Before reporting completion,
> run `./verify-ai-factory.sh --complete`. Fix findings introduced by the change,
> rerun the affected group and repeat the complete check. Report unresolved
> failures or missing prerequisites. A partial run cannot establish completion.

Report the group, result, duration, file and line where available, problem and
corrective action. Return zero only for a successful requested scope.
A missing tool must produce a failure and installation guidance. Verification
must never silently install dependencies or treat an incomplete check as green.

## One workflow per repository

The skill installs one independent workflow. The user will remove the old CI.
During migration it may run alongside the new workflow. The new gate must
work without the old workflow or its results. Avoid duplicate checks within
the new workflow, including those hidden inside aggregate hooks.

```mermaid
flowchart TD
    PR["Pull request"] --> W["ai-factory.yml"]
    PR -.-> OLD["Legacy CI during migration"]
    W --> P["Pre-commit on all files"]
    W --> V["Terraform validate"]
    W --> S["Additional security checks"]
    W --> T["Application tests"]
    W --> B["Applicable builds"]
    W --> L["Other analysis and coverage"]
    P & V & S & T & B & L --> G["AI Factory Gate"]
    G -->|All required checks passed| OK["Pass"]
    G -->|Failure or unexpected skip| KO["Report errors and fixes"]
```

Pre-commit runs fast hooks on affected files at commit time. Its CI job runs
`pre-commit run --all-files` for the configured fast hooks. Move Terraform
validation out of the ordinary commit and into its own parallel job and
local complete mode. Keep fast Terraform formatting in pre-commit.
Leave `terraform plan`, `terraform apply`, deployments and live cloud operations
outside verification.

The current pilot repository skips `gitleaks`, `knowledge-check` and
`static-checks` in the legacy pre-commit invocation. Separate steps run the
first two. Prove coverage of the third before counting it as covered.
If Ruff reads only 100 of 150 expected files, propose fixing its filter and
prove coverage of all 150. Avoid a second Ruff job to compensate.

```mermaid
flowchart TD
    A["Tracked files and changes"] --> B["Select applicable recipes"]
    B --> C["Python, Bash, Node.js and TypeScript"]
    B --> D["Go and Java"]
    B --> E["Terraform and Dockerfiles"]
    B --> F["GitHub Actions, secrets, Markdown, JSON and YAML"]
    C & D & E & F --> G{"Already covered by fast hooks?"}
    G -->|Yes| P["Pre-commit job"]
    G -->|No| J["Independent groups where useful"]
    G -->|Partial| R["Report gap and propose correction"]
```

Run independent jobs in parallel and let the others finish after a failure.
Cache environments and combine small checks when runner startup dominates.
Skip only work proven irrelevant to the change. A shared configuration change
must trigger affected groups. If impact is unclear, run all applicable groups.
Local complete and CI must agree on the verdict for equivalent inputs and base.
Test that optimization against a complete run before relying on it.

The following timing example illustrates parallelism. It excludes runner startup,
queueing and cache misses. These numbers are neither measurements nor targets.

```mermaid
gantt
    title Example verification time in seconds
    dateFormat X
    axisFormat %Ss
    section Parallel jobs
    Pre-commit :p, 0, 40s
    Security :s, 0, 25s
    Tests :t, 0, 35s
    Build :b, 0, 30s
    section Result
    Gate :g, 40, 2s
```

## Decision log

Later answers supersede earlier proposals. Q11 combines the previously separate
pre-commit workflow and CI into one workflow with independent jobs.

| Question | Confirmed outcome |
| --- | --- |
| Q1 | Complete Python and Bash on a copy of this repository first. Release still requires the other recipes. |
| Q2 | Keep demonstrably equivalent configurations. Recommend changes for actual gaps. |
| Q3 | Create independent CI. Leave legacy workflows for the user to retire. |
| Q4 | Flag uncertain occurrences as new for review. Avoid silent passes. |
| Q5 | Finish one block at a time. Use this coordinator and economical agents for targeted independent checks. |
| Q6 | Each repository owns a standalone installation. Reject a central reusable workflow. |
| Q7 | Maximize useful parallelism while keeping orchestration simple. |
| Q8 | Select relevant checks conservatively. Run the full applicable scope when impact is uncertain. |
| Q9 | Include applicable local tests and builds. Exclude deployments, plan, apply and live cloud operations. |
| Q10 | Provide one final gate with actionable diagnostics. Avoid duplicating pre-commit checks. |
| Q11 | Run the whole fast pre-commit group in parallel with other jobs in one workflow. |
| Q12 | Propose correcting partial hook coverage at its source. Verify the correction. |
| Q13 | Reproduce both pre-commit and additional CI checks locally with a thin wrapper over Python. |
| Q14 | Support incremental upgrades through audit, apply and prove. Preserve local customizations. |
| Q15 | Split out Terraform validation immediately. Measure before further splits. |
| Q16 | Keep fast file checks in hooks and expensive checks in separate groups. |
| Q17 | Provide fast feedback and a complete verdict that includes local edits. |
| Q18 | Default to complete verification. |
| Q19 | Support listing and rerunning groups. Use the same groups in CI. |
| Q20 | Exclude Terraform validation from ordinary commits. Include it in complete mode and CI. |
| Q21 | Fail with remediation when a required tool is missing. Keep installation in setup. |
| Q22 | Plan confirmed. Use the final skill, project and wrapper names recorded above. |

## Evidence and open work

These results come from earlier local trials. They do not establish that the
newly named product works or that GitHub has run the new workflow.

| Work | Evidence | Remaining work |
| --- | --- | --- |
| Python and Bash pilot | 85 setup tests passed. Fast passed 6/6 and full passed 11/11 with loopback for two Node.js tests. Added coverage for four extensionless Git hooks. | Reconcile seven differences. The second apply preserved 23 hooks and changed zero bytes but exited 1. |
| L1 comparison | 194 checks, additional YAML cases, 45 TFLint 0.55 checks, nine PMD cases and 36/36 replays. Eight comparisons on copies and five injected failures detected. | Unify comparison and file coverage. Resolve the two false passes below and the surviving zizmor mutation. |
| L2 Dockerfile | Rule selection proposed. | Review blocking rules before activation. |
| L3 Java and Spring | PMD reported 35 processing errors. | Resolve processing errors, prove module coverage and run a real build before trusting counts. |
| L4 Go | Configuration, suppressions and file coverage can mask failures. | Prove effective settings and expected files. Keep dx/infra static only, including copies. |
| L5 Python and Bash | Base rules tested. Expanded catalogs proposed. | Decide additional rules separately from pilot acceptance. |
| L6 CI | Earlier local simulation passed 10 groups with 91 expected outcomes, including 88 expected failures. | Adapt to the single workflow. Review independently, integrate comparison and coverage, verify Linux tools and hosted behavior. |
| L7 FinOps and L8 eng-aws | Local corrections exist in separate worktrees, uncommitted. | Reuse that evidence and validate the installed product on copies. |

### Why L1 still matters

An existing unused import can remain while a change introduces another.
Removing one old finding and adding a different one leaves the total unchanged.
Compare individual occurrences under D7. D30 also requires proof that each
expected file was checked.

```mermaid
flowchart TD
    A["Expected files and tool results"] --> B{"Complete and trustworthy?"}
    B -->|No| X["Fail with missing file or tool error"]
    B -->|Yes| C{"Same occurrence in the base?"}
    C -->|Yes| D["Existing finding"]
    C -->|New or uncertain| E["Flag for correction or review"]
```

- The pilot missed an import moved from function f to g. The L1 candidate
  caught it but missed a move between identically named functions in opposite
  conditional branches. Preserve both examples as regression tests.
- A clean file can conceal an excluded file with a new violation. Match the
  actual inputs to the expected set and explain justified exclusions.
- The mutation suite detected 64 of 65 variants. Add a case that detects a
  zizmor reader consuming only the first line.
- The offline base resolver tested a PR merge commit's first parent, the
  previous default-branch push SHA and the merge group base. Missing history
  must fail explicitly. Hosted checkout behavior remains unverified.

## Delivery sequence

```mermaid
flowchart TD
    A["Confirmed plan"] --> B["Python verifier and Bash wrapper"]
    B --> C["Python and Bash pilot on a copy"]
    C --> D["Close L1 comparison and coverage gaps"]
    D --> E["Complete remaining recipes"]
    E --> F["Build and test parallel CI"]
    F --> G["Complete creator skill"]
    G --> H["Validate on five repository copies"]
    H --> I["Ten hosted trials with separate authorization"]
    I --> J["Decide required checks and release readiness"]
```

1. Exercise both modes and single groups. Verify exit codes, missing tools,
   uncommitted changes and output for agents. Confirm the wrapper forwards
   arguments without implementing policy.
2. Prove the pilot on a copy. Accept an old finding, reject an introduced one
   and identify a skipped file. Merge the best tested comparison and coverage
   logic into one implementation. Repeat the L1 regressions.
3. Finish the [recipe catalog](setup-skill.md#coverage-by-family) and resolve
   outstanding rule choices. Cover GitHub Actions, Terraform, Dockerfiles,
   Java, Go, Node.js and TypeScript, Markdown, JSON and YAML. Bun waits for
   real code. Keep Docker and live cloud operations out of these trials.
4. Prove that CI and complete mode agree, including failed, cancelled and
   unexpectedly skipped checks. Measure cold and warm runs. Verify that a
   failed job leaves independent jobs running.
5. Exercise audit, apply and prove on copies of this repository, FinOps,
   eng-aws, rtp-sender and dx. Respect the static-only restriction for dx/infra.
   Record coverage, justified exclusions, open differences and repeatability.
6. Obtain separate authorization for hosted trials requiring a PR or ruleset
   change. Run the ten GitHub scenarios before deciding D4. The design
   confirmation does not enable branch protection or authorize publication.

## Review material

- [Current work and pilot history](../../NOW.md)
- [Roadmap and original decision register](spec.md#decisions)
- [Setup details and recipe contract](setup-skill.md)
- [Rule catalogs and trial results](rules-to-config.md)
- [Control families](../../guides/anti-slop-stack.md)
- [Earlier comparison prototypes](prototypes/)

The local L1 handoff was recorded in `tmp/ai-factory-resume/L1/HANDOFF.md`.
Its `round3/` directory contains the later candidate, logs and limitation cases.
These temporary files may disappear. The evidence and remaining defects above
are retained here for review.
