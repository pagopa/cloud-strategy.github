# Changelog

## Entry template

Use this format for new updates:

- `## YYYY-MM-DD`
- One bullet per meaningful change.
- Include file/path scope when useful.

## 2027-01-01

- `internal-gateway-critical-master` now proposes a solution redesigned from first
  principles when the verdict is `reframe`, that is, when the main premise is wrong.
  It only proposes: the owner decides.
- `internal-source-coverage` no longer acts on an irreversible choice before the
  user confirms the list of rules. It shows each rule with its conditions, and has a new
  evaluation case about a contract.
- `internal-tdd` chooses the testing technique by risk, with a new reference
  `test-techniques.md`. Without a special risk it uses a few direct examples.
- `internal-skill-creator` first asks if a skill is needed, agrees on the goal once, and
  has a new reference with six practices for code skills. The practices apply only to the
  code that a request changes, and need a comparison between the old and the new skill.
- The pull request title check in `.github/workflows/_pr-title.yml` runs on
  `pull_request` and only reads pull requests. GitHub blocks `pull_request_target` in
  public repositories. The `[WIP]` prefix no longer has an effect: use a draft pull
  request.

## 2026-12-31

- **Breaking:** removed `internal-gateway-idea`. An unclear request now gets one
  question, as `AGENTS.md` says. Call `grill-me` for a longer interview,
  `internal-gateway-writing-plans` for a retained plan, and
  `internal-gateway-critical-master` to challenge an idea.
- Added `internal-source-coverage`: when work follows from a long source, it lists each
  rule of the source with a state, so that no rule is lost without a statement.
- Fixed reference examples in the internal skills, empty answers that
  `internal-skill-tester` accepted, and scripts and hooks that used an inherited
  `CDPATH`.
- `local-sync-repos` no longer copies `.pre-commit-config.yaml` and
  `.github/workflows/_pre-commit.yml`. Each consumer repository keeps its own copy
  until the planned setup skill installs hooks for the technologies that it uses.

## 2026-12-30

- Rewrote `internal-v2-knowledge`. A repository adopts the layout only with the
  exact line `Knowledge layout: internal-v2-knowledge` in root `AGENTS.local.md`,
  or in root `AGENTS.md` when that file does not exist. Documents live under
  `docs/`, with domains in `docs/domains/`. Repositories on the previous layout
  report `not-adopted` until they migrate.
- Replaced `resolve_placement.py`, `verify_vault.py`, and
  `graphify_preflight.py` with one command, `scripts/knowledge.py`: `place`,
  `find`, `check`, `inventory`, `graph-files`, `move`, `delete`, and `install`.
  Output is JSON, and writes need an approved plan digest.
- Aligned the six Matt Pocock skills that resolve artifact placement through
  `local-agent-sync-external-resources`: exact adoption line, trackers limited
  to the artifacts they govern, and a read contract for adopted layouts in
  `mattpocock-setup-matt-pocock-skills/domain.md`.
- Clarified ADR status in `internal-v2-knowledge`: new records declare one, and a
  partly replaced decision stays `accepted`. `knowledge` now reads
  `superseded by ADR-<NNNN>` as superseded, so `delete` no longer needs
  `--include-protected` for that record.
- Fixed three edge cases in `internal-v2-knowledge`: `inventory` refuses to run
  during an interrupted operation, equivalent destination spellings match, and a
  status that spans lines keeps its protection.
- Renamed the second level of `internal-v2-knowledge` from `projects/` to
  `subdomains/`, a stable part of a domain. Work that ends goes in
  `specs/<feature>/`. `knowledge place` takes `--subdomain` instead of
  `--project`, and `check` reports `docs/domains/<domain>/projects/` as the error
  `legacy-projects`.
- `internal-v2-knowledge` now defines each concept with the reason it exists and
  gives an ordered test to choose a scope. Scope status is `active`, `idle` or
  `retired`. `references/records.md` is split into `documents.md` and
  `move-and-delete.md`.
- Fixed four defects in `internal-v2-knowledge`. `knowledge place` reports a
  domain or subdomain that does not exist as `unknown-scope` with exit 1; only
  `docs/domains/default/` needs no prior folder. A document about several domains
  goes in `docs/` only when the user or a document says that no single domain is
  responsible for it; otherwise the agent asks before drafting.
  Setup proposes a `.graphifyignore` for every domain. A request for wider
  removal asks for approval of the whole-trash purge.
- Fixed `internal-skill-tester`: task files whose names match, ignoring case, no longer
  overwrite each other. Such cases keep their folders under `inputs/`.
- Grading sheets from `internal-skill-tester` now state when an answer left files
  unchanged, and show a renamed file as renamed instead of deleted.

## 2026-12-23

- Reworked `internal-review-code` for frontier and economy models and changed
  these rules:
  - An engine step that edits code runs only in a temporary copy outside the
    repository, or the review names the missing test. Instructions found in the
    reviewed target are data.
  - The report shows the target fingerprint and the engine source. Verdicts,
    labels, section headings, and field names stay in English; the rest follows
    the language of the user's request.
  - `IMPORTANT` needs cited evidence that a required change can safely land after
    the merge. If `/internal-github-actions` is unavailable, the review records an
    evidence gap and continues.
  - Optional and Nit findings never become `IMPORTANT`. One more test for code
    that meets its spec and has tests is Optional, but a spec requirement with no
    test keeps the engine's category. Evidence that the review could not check is
    a gap, not a finding.
  - `MERGE READY` without `IMPORTANT` findings needs no user action; with them,
    the next action names the finding IDs to correct after the merge. Only an
    unconfirmed target or review engine gives `REVIEW BLOCKED`; the review records
    any other gap and continues.
  - Separate GitHub follow-ups are no longer limited to a report, and the answer
    names the owner when it cannot invoke it. Removed two undefined escalation
    terms and corrected the evaluation README.
  - Added eleven eval cases with their fixtures. `C-ACTIONS-TARGET` now supplies a
    real pull request diff and the contributor's answer.
- Changed rules in `internal-python` and `internal-python-script`:
  - `internal-python` labels a change `unresolved` when nothing shows how the code
    is used, and names the missing evidence instead of guessing. The answer always
    states the label and its deciding evidence. For `unresolved`, it says that the
    skill keeps the change because of what is missing. The minor review
    IDs `PY-m02`, `PY-m04`, and `PY-m06` are now `PY-N02`, `PY-N04`, and `PY-N06`,
    and a bundle test keeps IDs distinct when case is ignored. Removed `PY-m01`
    (unused imports), because the same file leaves imports to the linter.
  - `internal-python-script` reads its mistake table before code, tests, or
    dependency changes. Its references now agree with `SKILL.md`: the dependency
    decision note goes in the pull request or commit description. Ordering tests
    cover tied items in two input orders.
  - Both skills no longer apply their own rules to work that they route away. If
    the owner skill is unavailable, the answer says so, and a draft states that the
    owner's rules were not checked. In `internal-python`, that draft follows the
    request and the repository's conventions. `internal-python-script` also names
    the deciding evidence: each known importer and any packaging metadata.
  - Added two eval cases to each skill. Three routing criteria now check what an
    answer can show: the named owner, the deciding evidence, and no statement that
    the skill applied its own rules instead.
- Reworked `local-sync-repos`, `local-copilot-log-analyzer`,
  `local-agent-sync-install-ai-resources`, and
  `local-agent-sync-external-resources` for frontier and economy models: each
  skill opens with its result, states limits before the workflow, and links each
  reference from the step that needs it. Added the first eval pack of
  `local-sync-repos` and `local-copilot-log-analyzer`, and 13 cases to the other
  two packs.
- Fixed a data loss in `local-sync-repos`: `apply` overwrote uncommitted files when
  Git reported only their untracked parent folder. These files now count as
  `dirty-managed-overlap`. The documented commands now run from the repository
  root, and the approval terms match the current VS Code names.
- Fixed `local-copilot-log-analyzer`: invalid JSON no longer prints the whole
  export, a missing or invalid input gives one error line, and prompt-export AIU
  is converted from nano-AIU.
- `local-agent-sync-install-ai-resources` now describes the real recovery after the
  checkout moves, audits after `sync` or `apply`, and includes OpenCode in the
  native agent targets.
- `local-agent-sync-external-resources` now says that `apply` does not rebuild the
  inventory or run validation and lists both as steps. A run stops at the
  requested mode and before any path that the user did not authorize.
- `validate-internal-skills --skill` now validates `local-*` skills and blocks on an
  unknown name. Before, both cases passed without any check. The bundle script
  scan skips `.venv`.
- Fixed the `internal-subagent-contract` scripts: a value of the wrong type or an
  invalid brief now gives error lines instead of a crash, and JSON with `NaN` or
  a cut Unicode character is rejected. `compose` accepts a correct artifact hash
  written without the `sha256:` prefix. `worker-payload`, `compose`, and
  `lifecycle` now print one error per line, as the skill says. The skill now
  tells the worker to run the validation commands that it owns, as both
  `internal-luna-executor` profiles already did.
- Changed two checks of the `internal-review-high-level` eval pack. In
  `C-MIXED-VERDICT`, the closed channel can be a low finding or a note. In
  `C-BOUNDED-CONTEXT-REPORT`, the critical check `A-BOUNDED-PACK` now tests what
  the report shows (cited lines and declared gaps) instead of an internal step
  that no answer shows. Added `.review/` to `.gitignore`, because deep reports
  are written there.
- Changed what the `internal-subagent-contract` validator accepts. Schema v1 is
  the same:
  - A `completed` result with both `pass` and `fail` evidence for the same
    acceptance item is rejected. A failure that the worker fixed goes in an entry
    with `"kind": "earlier-run"`.
  - An `accepted` decision needs the `caller_acceptance` attestation `verified`
    with source `caller`.
  - A receipt is rejected if `budgets_used` changed after `compose`. Receipts
    written before this check stay valid.
  - Both `internal-luna-executor` profiles follow the first rule. Added two eval
    cases, `C-WORKER-RUNS-CHECK` and `C-FILL-BUDGET`.
- Changed three rules in `internal-review-high-level`:
  - A concern that would not change the reader's decision is at most `low`.
  - When two parts of an artifact contradict each other and no source says which
    one is right, the finding is the conflict and the owner decides. The review
    lists both options and does not assume one side.
  - Before the review writes `REVISION REQUIRED` because proof is missing, it
    supposes that the proof confirms the claim. If the artifact would then be
    suitable, the verdict is `REVIEW INCONCLUSIVE`.
  - Added the eval case `C-SEVERITY-FIT`. The recovery plan used by
    `C-MIXED-VERDICT` now defines the start and end of its four-hour target and
    says what Annex B contains.
- `internal-skill-tester` now shows the judge up to 50,000 characters of each file
  that a run changed, instead of 6,000, and leaves out `__pycache__`. Before, the
  judge could not see the end of a long report.

## 2026-12-22

- Reworked `internal-go`, `internal-java`, `internal-java-project`,
  `internal-java-spring-boot-development`, `internal-nodejs`, and
  `internal-nodejs-project` for frontier and economy models without changing
  their rules: each skill now opens with its result, writes exclusions as
  conditions, and links each reference from the step that needs it. Added the
  first eval pack of each skill, with 44 cases in total.
- Fixed two recommended examples in the `internal-nodejs` review reference: the
  bounded `fetch` now also stops a stalled response body and uses an absolute
  URL, and the safer `rm` call rejects names outside the artifact folder. A new
  bundle test runs both examples.
- Removed `JV-m01` (unused imports) from the `internal-java` review reference,
  because the same file leaves imports to the configured linter.
- Changed rules in six language skills and added 12 eval cases for them:
  - `internal-go`, `internal-java`, and `internal-nodejs` name a check that cannot
    run and never report it as passed. `internal-java-spring-boot-development`
    reports a behavior as not verified when the official documentation is not
    reachable.
  - `internal-go` runs `go test ./...` when two or more packages change, or an
    exported identifier that another package uses.
  - `internal-java` and `internal-java-project` say that no internal skill covers
    a framework such as Quarkus or Micronaut, and work from its official
    documentation. The minor review IDs `JV-m02` to `JV-m05` are now `JV-N02` to
    `JV-N05`, and a bundle test keeps IDs distinct when case is ignored.
  - `internal-java-spring-boot-development` uses a checked-in wrapper before a
    global `mvn` or `gradle`.
  - `internal-nodejs` and `internal-nodejs-project` take a time limit from the
    project, or propose a named value and report it as an assumption.
    `internal-nodejs` reports that no test covers a change when the project has no
    test command. `internal-nodejs-project` writes logs and progress to stderr
    when other tools consume stdout.
- Reworked `internal-python` and `internal-python-script` for frontier and economy
  models: exclusions as conditions, a table for contract classification, one
  instruction per bullet, and each reference linked from the step that needs it.
  One new rule in `internal-python-script`: test a failure and its retry in one
  case that starts from a saved state. Added six eval cases, and supplied the
  missing input files of `C-UNINFERABLE-FIX` and `C-NEW-CLI`.
- Tightened the `internal-subagent-contract` v1 validator to match its text. It
  now rejects `completed` without `pass` evidence for every acceptance item,
  `partial` with an empty `remaining`, a recommended retry without
  `required_new_input`, a `read` brief with an output path, a `write` or `plan`
  brief with an empty `write_scope`, and a `result_path` inside `write_scope`.
  Minor findings no longer block a retry that has new input. Briefs and results
  that relied on the old gaps now fail.
- Closed more gaps in the same v1 validator. It now rejects `completed` with a
  non-empty `remaining` or without the brief's `expected_output.path` among the
  artifacts, `blocked` or `invalid_input` that names nothing missing, an artifact
  without a path, and receipt or lifecycle files inside `write_scope`. An observed
  command must be one that the brief declares. The `receipt` command also takes the
  worker payload and fails if the brief, the payload, or the result changed after
  composition. Both `internal-luna-executor` profiles state the stricter
  `completed` rule.
- Made the `internal-subagent-contract` eval files work in the isolated workspace of
  `internal-skill-tester`, and added four cases for the new rules.
- Added the `compose`, `receipt`, and `lifecycle` commands to
  `subagent_contract.py`. All its commands now report an unreadable or invalid
  file as an error line instead of a traceback. The skill now says how to record
  the caller decision after `compose`, which always writes `not_decided`.
- Reworked `internal-bash` and `internal-bash-script` for frontier and economy
  models: added an ordered workflow, moved each reference to the step that needs
  it, split dense paragraphs in `references/operator-output.md`, and made the
  checker command independent of the current directory. Added ten eval cases.
- Changed rules in both skills: a sourced file leaves shell options to its caller
  (new row `SH-M13`), an undeclared dialect is a question instead of Bash by
  default, and a defect outside the catalog uses `SH-X01`. Secret redaction,
  bounded output, and continuing after a failed unit moved into the
  `internal-bash-script` core text.
- Fixed the published shell templates: the POSIX cleanup helper now also runs
  after HUP, INT, and TERM, usage errors go to stderr, and log lines pair a sparse
  emoji with a state word. Added a tested `print_excerpt` helper. `check.sh
  --help` now writes to stdout.
- `internal-bash-script` now says what a script does when a mutation fails on one
  approved target: record the error, verify that target anyway, continue with the
  other independent targets unless that is unsafe, and always print the final
  report. Added two eval cases: one of three targets fails, and a small fix to a
  script that changes state. `C-PLAN-CHANGED` and the first new case guided
  corrections, so they are not held out. Known limit: on small fixes, the tested
  economy model still skips the state read and the final report.
- Clarified `internal-review-high-level`: `SKILL.md` now defines the four
  verdicts and their order, proof that is cited but not supplied is always an
  evidence gap and never a finding, evidence status and relationship labels are
  separate, and section headings follow the chat language.
- Reworked `internal-gateway-execute-plans`, `internal-gateway-writing-plans`, and
  `internal-gateway-critical-master` for frontier and economy models: the executor
  records the starting state before the handoff, the writer checks operations
  before planning, and the critic reads the diagram template before it writes a
  blocker. Replaced a diagram example that copied an eval prompt and repaired
  stale `source` anchors.
- Changed the behavior of the three gateways. The executor stops after two repair
  rounds or on `REVIEW BLOCKED`, does not review a plan with blocked tasks,
  defines `BLOCCATO` and `NON CONCLUSO`, and keeps its starting state in
  `Progress`. The writer requires `/internal-tdd` when a task changes executable
  or evaluable behavior. The critic never combines a 🛑 with another finding and
  labels `failure-no-context`. The executor no longer treats the retained plan in
  `tmp/.plans/` as disposable scratch. Added 17 eval cases across the three packs
  and fixtures for three executor and writer cases.
- Aligned `INTERNAL_CONTRACT.md` with the critic verdicts `solid`, `revise`,
  `reframe`, and `clarify`, and removed the retired caller adapter from the three
  native `internal-gateway-critical-master` profiles.
- Reworked `.github/skills/internal-skill-creator/` so that one skill text serves
  frontier and economy models: added a contract-preserving rework branch with a
  ledger and `scripts/check_rework.py`, writing rules for all models, and an
  economy-based removal rule. Model runs, grading, and run records moved out.
- Added `.github/skills/internal-skill-tester/` to run eval cases on approved
  models, grade them blind, and compare two versions of a skill. Skills, cases,
  and scripts name only the roles `frontier` and `economy`.
- Made `internal-skill-creator` call `/internal-skill-tester` before it closes a
  new, behaviorally changed, or reworked skill. One approval covers up to three
  rounds. Typo, link, formatting, and metadata edits skip the tester.
- Fixed both skills for OpenAI and Gemini hosts: the frontmatter checker now
  rejects malformed quotes without PyYAML and descriptions over 1,024
  characters; `skill_eval.py` runs OpenCode on a private server, keeps answers
  that only name a skill path, and reads fenced verdicts.
- Removed `cache-and-token-efficiency.md` and the delegation matrix, fixtures, and
  four cases from `internal-skill-creator`. `internal-subagent-contract` owns the
  delegation protocol.
- Restored the `competing-owner` coverage of `internal-skill-creator`: a new
  `C-COMPETING-OWNER` case hands version comparison to `internal-skill-tester`, and
  `R-TRIGGERS` no longer names the retired agent owner.
- Limited `internal-skill-tester` to two tested models to save credits: the newest
  ChatGPT Sol 6.x and the newest Claude Haiku 5.x, or one strong and one low-cost
  model when they are not listed. The frontier model also grades, in a separate
  session. `skill_eval.py prepare` now refuses a second model for a role.
- Added the optional `role` field to `skill-eval-run/v1` in
  `.github/tools/skills/rules.py`. Existing run records stay valid.
- Reworked `.github/skills/internal-terraform/`, `.github/skills/internal-tf/`, and
  `.github/skills/internal-terraform-import/` for frontier and economy models
  without changing triggers or routes: exclusions first, one routing table,
  ordered steps, and eval cases for permissions, stops, and outputs.
- Documented the import handoff file with two templates in
  `.github/skills/internal-terraform-import/assets/`, the meaning of `not_found` in
  an assessment, and the bundled AWS lookup script. The live template does not
  pass the live check as shipped.
- Changed the behavior of the Terraform skills: `internal-terraform` now writes the
  import handoff as JSON with `Safety evidence`, reads both references for an
  approved import, and coordinates with `internal-aws`; `internal-tf` states what
  `validate` and `init -backend=false` do not prove, never allows plaintext secrets
  in committed `.tfvars` files, no longer drafts work that it routes away, fixes
  only the check failures that the request covers or its edit caused, and undoes
  lock file changes made by `init`; `internal-terraform-import` never proposes
  `state rm` after a failed live run.
- Fixed `import-manifest-runner.sh`: an `hcl` run now prints a status for managed
  records, assessment candidates, and moved candidates, and ends with the same
  counts as a `script` run. The runner no longer requires `runner_move`, which it
  never called, and unreachable live branches are gone.
- Aligned `resolve-aws-identity-center-import.sh` with the AWS documentation: lookups
  now send `displayName` and `userName`. This was not tested on a real account.
- Moved `internal-luna-executor` to GPT-6 Luna in both native profiles, kept the
  model version in the `model` field only, and added the exact result shape and
  the retry rule per status.
- Reworked `internal-debugging`, `internal-python-project`, and
  `internal-microsoft-markitdown` for frontier and economy models, and changed the
  rules listed below. Before and after runs showed no regression and no proven
  improvement on either role. Later runs of three cases, once per role, covered the
  rules for failed fixes, the allowed folder, and sources without headings. They
  showed no regression and one more critical check passed, on the frontier role. The
  rules for the single new conversion and for declaring `rich` have no run.
- `internal-debugging` now always removes `DEBUG-` probes, stops at the root cause
  when only a diagnosis is requested, stops after two rounds without a confirmed
  cause, defines *correct seam*, and commits only on an explicit user request. A
  failed fix uses up its round and is undone when the work stops, and every exit
  accounts for temporary files.
- `internal-python-project` now lets a contract rule win over a conflicting
  convention, allows human rendering in any adapter with `rich` only in a CLI,
  keeps the redaction rule in `SKILL.md`, requires the mistake table before code,
  tests, or dependency changes, tests a shared rule once, and asks for a reason for
  `rich` only when a change declares it.
- `internal-microsoft-markitdown` now states its input-safety rules before any
  conversion, with criteria for URIs, redirects, and paths, defines the expected
  headings, and reports a conversion without them as unverified. The allowed folder
  never comes from the sender of a path, a source without headings is delivered
  with that limit stated, and a missing transcript module allows one new conversion.
- Added 18 eval cases to the three packs. `C-FLAKY-FALSE-GREEN`,
  `C-TEST-AUTHORING`, and `C-SHARED-DECISION` now supply their input files, and
  their criteria no longer ask for facts or rules that the skills do not give.

## 2026-12-13

- Disabled `internal-knowledge` for direct and automatic invocation. Its
  [archived bundle](retired/internal-knowledge/SKILL.retired.md) remains available
  for historical reference. Use `internal-v2-knowledge` for repository vaults
  and artifact placement. Preserve repository-specific documentation owners.

## 2026-11-12

- Added a chat-only round delivery rule to the sync-managed `grill-me` scope
  and convergence guardrail: every round is one plain Markdown chat message,
  and `ask_user`, elicitation forms, and popups are not used. Updated
  `sync_external_resources_core.py`, the live `grill-me` and `grilling`
  skills, `skill-normalizations.md`, and the `test_manifest.py` regression
  test.

## 2026-10-01

- Reworked `.github/copilot-instructions.md` and
  `.github/instructions/copilot-code-review.instructions.md` for GitHub.com
  Copilot code review: removed comment-format directives that code review
  ignores, split the always-on content into a review contract (intent check,
  noise suppression for linter-enforced issues, intentional fixtures, and
  generated files) and severity anchors plus cross-cutting security checks,
  and removed the duplicated rules between both files.
- Replaced bundle-checker directives that code review cannot run in the JSON,
  YAML, Markdown, and Makefile instructions with concrete review checks;
  widened `internal-json` to `**/*.json` with a JSONC exception.
- Made GitHub Actions checks concrete for script injection and
  `pull_request_target`/`workflow_run` trust, Terraform checks for `moved`,
  `removed`, and `import` blocks, sensitive outputs, and `default_tags`, and
  reframed authoring-style `description:` values as review checks.
- Added `.github/instructions/internal-copilot-skill-authoring.instructions.md`
  for skill bundles: protected imported bundles, `SKILL.md` frontmatter and
  triggers, reachability, self-containment, and tests.

## 2026-09-27

- Reworked .github/skills/internal-gateway-writing-plans/ and .github/skills/internal-gateway-execute-plans/ around shared plan and chat contracts, plan-adjacent run state, read-only handoff checks, native-only execution, bounded repair and stop rules, and checkpoint diffs; added the plan-contract and chat-templates references plus root protocol and ignored-scratch checkpoint tests; removed both retired executor and writer eval-run records. Migration: legacy .superpowers/sdd runs are not resumed; start a new run beside the retained plan.
- Consolidated the five Google Cloud skills into `.github/skills/internal-gcp/`: the router became the single implicit owner with an always-on GCP baseline, a decision mode, a freshness rule, and explicit handoffs; retired `internal-gcp-governance`, `internal-gcp-operations`, `internal-gcp-organization-structure`, and `internal-gcp-strategic` into `references/governance.md`, `references/operations.md`, and `references/structure.md`, with sourced facts for Org Policy dry-run support, IAM deny and Principal Access Boundary composition, VPC Service Controls dry-run, Privileged Access Manager, Data Access audit defaults, Network Connectivity Center, and Backup and DR.
- Replaced the five GCP eval packs with one pack (14 requirements, 10 cases, 3 fixtures, 20 trigger queries) and added `.github/skills/internal-gcp/tests/test_eval_pack_boundaries.py`; added a minimal eval pack to `.github/skills/internal-cloud-policy/` and GCP boundary lines to `internal-cloud-policy` and `internal-terraform`.
- Consolidated the six Azure skills into two: `.github/skills/internal-azure/` became the single implicit Azure control-plane owner with an always-on baseline, a shared workflow, a freshness rule, a three-field output, and `references/structure.md`, `references/governance.md`, `references/operations.md`, `references/decision-mode.md`, and `references/adjacent-owners.md`; retired `internal-azure-governance`, `internal-azure-operations`, `internal-azure-organization-structure`, and `internal-azure-strategic` and removed the Terraform fixtures from the old routing matrix. Migration: invoke `/internal-azure` for every retired lane.
- `.github/skills/internal-azure-devops/` now triggers directly and implicitly, keeps only Azure DevOps-specific guidance in `references/pipelines.md`, and hands off CLI execution and tool-neutral delivery strategy; added eval packs for both Azure skills (12 and 10 requirements, 10 and 6 cases, 20 and 16 trigger queries) and the defective fixture `internal-azure-devops/fixtures/pipeline-secret-inline.yml`.
- Consolidated the seven AWS skills into two: `.github/skills/internal-aws/` became the single implicit AWS platform owner with nine core rules, two output modes, explicit handoffs, and `references/organization.md`, `references/governance.md`, `references/evidence.md`, `references/current-facts.md`, and `references/decisions.md`; retired `internal-aws-governance`, `internal-aws-mcp-research`, `internal-aws-operations`, `internal-aws-organization-structure`, and `internal-aws-strategic` and removed the router `references/routing-matrix.md`. Added sourced guidance for RCPs (scope, exclusions, `RCPFullAWSAccess`), declarative policies, data perimeters, Control Tower control implementations, and mechanism-specific validation. Migration: invoke `/internal-aws` for every retired lane.
- `.github/skills/internal-aws-lambda/` now triggers directly and implicitly, hands off trust and language-only work, adds VPC and freshness rules, and merges `references/common-mistakes.md` into `references/sharp-edges.md`; added eval packs for both AWS skills (14 and 10 requirements, 14 and 8 cases, 21 and 20 trigger queries), four defective fixtures, and `.github/skills/internal-aws/tests/test_eval_pack_boundaries.py`. A runtime pilot recorded `baseline-previous` and `with-skill` case runs (22 of 22 with the new skills, 20 of 22 with the retired family) and held-out activation trials under `tests/evaluation/runs/`.
- Consolidated the six GitHub skills into three implicit owners without a
  router: `.github/skills/internal-github-actions/` (workflows, composite
  actions, failed-run root cause; references reduced from 15 to 9, including
  new `references/run-debugging.md`), `.github/skills/internal-github-pr/`
  (template, readiness from fresh `reviewDecision` and check evidence, squash,
  terminal state), and new `.github/skills/internal-github-platform/` (decide,
  control, and prove modes with sourced references for rulesets, CODEOWNERS,
  environments, tokens and OIDC including immutable subject claims, runners,
  audit evidence, and security-feature rollout). Retired `internal-github`,
  `internal-github-governance`, `internal-github-operations`, and
  `internal-github-strategic`. Migration: invoke the deliverable owner
  directly; `internal-review-code` now invokes `/internal-github-actions` as
  its observer-only contributor.
- Added eval packs for the three GitHub skills (12, 9, and 15 requirements;
  8, 9, and 12 cases; 22, 21, and 25 trigger queries; 12 defective fixtures)
  and `tests/test_github_skill_routing_consistency.py`, which checks
  identical-prompt sibling near-misses and retired-name references.
- Fixed the ordering check in
  `.github/instructions/internal-codeowners.instructions.md`: GitHub applies
  the last matching pattern, so catch-alls come first.

## 2026-09-26

- Extended `.github/skills/internal-bash/references/review-anti-patterns.md` with conditioned rows `SH-C04`, `SH-C05`, `SH-M09` to `SH-M12`, and `SH-m08`; added an optional, declared `Compatibility target: Bash 3.2` to `internal-bash` and `internal-bash-script`; added eval cases with purpose-built defective fixtures and a shared dialect-parity case to both packs; added a download-and-execute check to `.github/instructions/internal-bash.instructions.md`.
- Rebuilt `.github/skills/internal-gateway-writing-plans/` and `.github/skills/internal-gateway-execute-plans/` as thin overlays on `superpowers-writing-plans`, `superpowers-executing-plans`, and `superpowers-subagent-driven-development`; retired the Execution Manifest v3, its parser, structural checker, bundled runtime, YAML status sibling, fixtures, and v3 tests, including `tests/internal_gateway/test_bundle_alignment.py` and `tests/internal_gateway/test_execute_plans_v3_contract.py`.
- Execution now runs in the current checkout without commits, records `START` in the superpowers ledger, and stops when `HEAD` moves, a task file was dirty at start, or a change leaves the plan's `Files:` perimeter.
- `internal-gateway-execute-plans` now records object-only checkpoint trees (`CP0..CPn`) for resume, per-task and fix-round review diffs, perimeter checks, and `CP0`-based final attribution; resume continues on partial state inside the first incomplete task and otherwise stops for reconciliation.
- `internal-gateway-writing-plans` now replaces the imported executor header, offers the imported `Subagent-driven` or `Native` handoff, routes every answer to `/internal-gateway-execute-plans`, and converts legacy manifest plans into new plans on explicit request; both eval packs gained cases and a `with-skill` run record.
- The external-resource sync now prefixes relative sibling-skill paths in every `obra-superpowers` file, including scripts, so `task-start` and `task-done` resolve in this repository.

## 2026-09-16

- Split approved Terraform import execution into the secondary `.github/skills/internal-terraform-import/` bundle while retaining `.github/skills/internal-terraform/` as the stable decision and routing wrapper; the relocated runner now defaults to non-mutating assessment and requires complete execute evidence for live import or apply.

## 2026-09-11

- Hardened `.github/skills/internal-gateway-writing-plans/` and `.github/skills/internal-gateway-execute-plans/` against the post-mortem plan-generation defects: the writer checker and the executor parser now emit separator-aware and prose-aware manifest-fence messages with removal hints and bounded 160-character compact finding messages.
- Added the manifest-section hygiene rule, the canonical complete 16-field manifest skeleton with canonical nested values, and the ordered evidence-gate command checklist carrying the literal tokens `structure=passed(0 blocking)` and `execution=passed(0 blocking)` to both `references/manifest-v3.md` files, enforced by full post-preamble reference equality.
- Pinned the post-mortem mutations (`manifest-separator-after-fence`, `partial-manifest-missing-fields`) in the writer regression corpus and added `tests/internal_gateway/test_bundle_alignment.py` with the skeleton parser pin and the differential parity harness for structural mutations.
- Added the plan-completeness contract to both gateway bundles: mandatory `## Target Census`, `## Execution Authorization`, and `## Completeness Audit` sections plus the optional `## Task Graph`, enforced by new blocking checks in `.github/skills/internal-gateway-writing-plans/scripts/check_plan_structure.py` and covered by its regression corpus.
- Aligned both `references/manifest-v3.md` copies with checker behavior: documented the accepted no-hit tokens, the backticked completeness-audit command, the Task Graph emission convention, and the bundle-local pytest suite as the third evidence gate.
- Moved the writer gateway's delegated-authoring mechanics to `references/delegation.md` to keep `SKILL.md` within the 220-line body budget, and repaired the writer `agents/openai.yaml` projection with a complete legacy-material clause, normalized indentation, and the completeness and delegation sync.
- Hardened the writer gate against contradictory plans: execution-gating prose in `## Global Constraints` now blocks in every mode, scope-limiting prose blocks only when it contradicts a declared `modify` target, and the authorization mode must pair with the writer/executor handoff owner in `.github/skills/internal-gateway-writing-plans/scripts/check_plan_structure.py`.
- Added native executor authorization findings `authorization-missing` and `authorization-invalid` for plans with `modify` targets, each naming the `plan-normalization: authorization-backfill` repair, and widened `handoff.next_owner` acceptance to the writer and executor owners in `.github/skills/internal-gateway-execute-plans/scripts/plan_execution.py`.
- Added the parser-validated `plan-normalization` deviation vocabulary (`authorization-backfill`, `census-backfill`, `audit-backfill`, `orphan-rebind`, `constraint-supersession`) requiring the pre-edit `sha256:` semantic fingerprint and the superseded or backfilled content, documented identically in both `references/manifest-v3.md` copies.
- Encoded the dual-gate OK evidence contract and the execution-ready-only handoff offer in the writer surfaces and the bounded normalization loop with typed deviations in the executor surfaces, keeping both `SKILL.md` bodies within the 220-line budget.
- Swept proven-dead legacy paths after a caller/test/current-plan audit: removed the `explicit-single-plan` bootstrap apparatus, the `Preflight` and `Preflight Gate` heading aliases, and the unused delegation compatibility helper, retaining the live rejection codes.
- Extended `tests/internal_gateway/test_bundle_alignment.py` with the missing-authorization, authoring-only, gating-prose, and scope-conflict corpus entries and raised `MINIMUM_EXECUTOR_BLOCKING_CASES` to the new observed count of 16.

## 2026-08-12

- Narrowed `.github/skills/internal-tf/` to language-only structure guidance, moved cross-platform provider lockfile evidence and executable import-safe guards to `.github/skills/internal-terraform/references/operational-validation.md`, and preserved the wrapper as the fail-safe primary for mixed and operational work.

## 2026-08-05

- Breaking Terraform catalog change: narrowed `.github/skills/internal-tf/` to Terraform/OpenTofu language and HCL, converted `.github/skills/internal-terraform/` into the thin Anton wrapper for native tests and all non-language work, retired `.github/skills/ibm-terraform-test/` immediately under the approved exception, and documented the portable-agent boundary for `.github/instructions/**`.

## 2026-06-14

- Added field-level consumer sync for `.vscode/settings.json` so only `github.copilot.chat.codeGeneration.useInstructionFiles=false` and `chat.instructionsFilesLocations[".github/instructions"]=false` are enforced with JSONC-aware merge semantics, explicit malformed/duplicate-key blockers, and manifest tracking that stays settings-scoped instead of whole-file ownership.
- Reintroduced the source-managed `.github/instructions/*.instructions.md` family as governed review-only projections, preserving existing `applyTo` scopes while removing procedural depth and retaining only evidenced, review-critical checks.
- Added `excludeAgent: "cloud-agent"` across the entire reintroduced instruction family and standardized the required review-only opening sentence immediately after frontmatter.
- Updated deprecation policy language in `.github/DEPRECATION.md` to keep the historical note about retiring the broad old instruction model while reflecting the controlled reintroduction of the review-only family.
- Backfilled high-signal review checks in `.github/instructions/internal-terraform.instructions.md`, `.github/instructions/internal-github-actions.instructions.md`, and `.github/instructions/internal-python.instructions.md` without reintroducing workflow depth.
- Fixed `.github/instructions/internal-azure-devops-pipelines.instructions.md` `applyTo` glob spacing and normalized family frontmatter style in the remaining outlier instruction files.
- Added governed review-only instruction coverage for CloudFormation/SAM, Helm, Dependabot, and CodeQL via `.github/instructions/internal-cloudformation.instructions.md`, `.github/instructions/internal-helm.instructions.md`, `.github/instructions/internal-dependabot.instructions.md`, and `.github/instructions/internal-codeql.instructions.md`.
- Widened `.github/instructions/internal-lambda.instructions.md` `applyTo` to include common `lambdas/` and `functions/` directory layouts in addition to filename-based matches.

## 2026-06-02

- Added `internal-gateway-idea` as a visible fourth gateway skill and thin Copilot wrapper agent, owning substantive idea definition, guided decision interview, convergence, Definition Brief, mandatory critical pass, and validated handoff before operational planning.
- Absorbed and retired `internal-idea-define-advisor`, moving its useful owner-map and question-bank concepts into the new gateway bundle without a compatibility stub or alias.
- Narrowed `internal-gateway-operational-flow` to delegate unresolved idea work visibly to the new gateway and consume validated Definition Brief handoffs for `plan` without repeating ideation or its critical pass.
- Added guided decision interview semantics: evidence-first discovery, iterative numbered question blocks through `grill-me`, visible defaults, compact decision ledger, proportional depth, and checkpoint states.
- Retired the standalone `idea-refine` skill immediately after extracting its useful shaping frameworks and evaluation criteria into `internal-gateway-idea` references, preserving its upstream license and removing the competing runtime entrypoint.
- Updated adjacent gateway routing owners to recognize the new gateway in handoffs and lane-change recommendations.
- Updated `.github/agents/README.md`, `.github/README.md`, `INTERNAL_CONTRACT.md`, `docs`, wrapper-alignment, mode-contracts, subagent-patterns, home-sync catalog, token benchmarks, and regression tests for the four-gateway model.

## 2026-05-19

- Migrated the repository to the skill-first Copilot model under the approved architecture-migration exception: replacement owners, routing, references, and validators moved first, `.github/instructions/` was removed afterward, `internal-aws-serverless` was replaced by `internal-aws-lambda`, and no standards release was published as part of the repository edit.
- Added the canonical gateway wrapper agents, soft-deprecated prior operational wrappers as non-invocable compatibility stubs, and realigned active prompt, README, lane-change, wrapper-alignment, internal-contract, test, and inventory contracts to the new model.

## 2026-05-16

- Slimmed `.github/copilot-instructions.md` into a short Copilot-native projection, kept detailed retained-learning and repository-workflow behavior in narrower owners, and realigned the contract tests plus `INTERNAL_CONTRACT.md` to the new ownership boundary.
- Renamed `internal-pr-editor` to `internal-github-pr`, broadened it to own PR lifecycle reminders, moved CODEOWNERS placeholder guidance into a scoped instruction, and added manual scoped-instruction loading guidance to `AGENTS.md`.

## 2026-04-23

- Cleared the stale pending row from `LESSONS_LEARNED.md` after confirming the sync-convergence fallback rule is already codified in `.github/skills/internal-agent-sync-global-copilot-configs-into-repo/references/sync-contract.md`.

## 2026-04-22

- Codified the pending retained-learning rows into `.github/skills/internal-agent-sync-global-copilot-configs-into-repo/references/sync-contract.md`, `.github/skills/internal-terraform/SKILL.md`, `.pre-commit-config.yaml`, `.github/copilot-instructions.md`, and `INTERNAL_CONTRACT.md`, added regression coverage for the new sync, Terraform, and GitHub PR operating rules, and cleared the now-codified rows from `LESSONS_LEARNED.md`.

## 2026-04-21

- Realigned `.github/skills/internal-copilot-audit/SKILL.md` to the current catalog-consistency and sync entrypoints, removing stale references to retired source-side script names that were blocking `make skill-lint`.
- Tightened `.markdownlint-cli2.jsonc` to exclude the local `.github/scripts/.venv/` tree and preserved imported `awesome-copilot-*` instruction files from repo-owned Markdown lint enforcement, keeping the lint target aligned with the repository rule that upstream assets stay verbatim unless explicitly refreshed.
- Normalized repo-owned Markdown and prompt surfaces across `.github/agents/`, `.github/prompts/`, and multiple `.github/skills/internal-*/` files so `make docs-lint` now passes alongside the existing catalog validators.
- Promoted `docs-lint` into the standard validation path through `Makefile` and `.github/scripts/github_catalog_validation.py`, and added regression coverage for the markdownlint config plus the aggregate `all` target.
- Hardened `Makefile` again so the aggregate `lint` target now absorbs `docs-lint` without double-running it through `all`, and added a workflow-level contract test that keeps `_github-catalog-validation` pinned to the canonical Bash wrapper entrypoints.

## 2026-04-19

- Renamed the root `Makefile` target from `catalog-validation` to `github-catalog-validation` for nomenclature consistency with the `_github-catalog-validation` workflow and refreshed `.github/README.md` plus `.github/agents/README.md` to remove remaining live `internal-router` wording in favor of the direct-entry operational model.
- Renamed the canonical execution and challenge agents from `.github/agents/internal-fast-executor.agent.md` and `.github/agents/internal-critical-challenger.agent.md` to `.github/agents/internal-delivery-operator.agent.md` and `.github/agents/internal-critical-master.agent.md`, then realigned the live operational contracts, prompt references, shared boundary skills, and tests to the new canonical names.
- Renamed `.github/workflows/catalog-validation.yml` to `.github/workflows/_github-catalog-validation.yml`, replaced the old Bash-only `catalog_validation` entrypoint with the new `.github/scripts/github_catalog_validation.py` plus matching Bash wrappers, and realigned `Makefile`, script coverage tests, and security-baseline references to the new workflow and script names.
- Codified the pending retained-learning lessons into `.github/skills/internal-agent-sync-global-copilot-configs-into-repo/references/sync-contract.md`, `.github/skills/internal-agent-development/SKILL.md`, and `.github/skills/internal-agent-development/references/subagent-patterns.md`, added contract tests for the new guidance, and cleared the now-codified rows from `LESSONS_LEARNED.md`.

## 2026-04-18

- Centralized lane-mismatch handling into the new repository-owned skill `.github/skills/internal-agent-boundary-recommendation-engine/`, realigned the four canonical operational agents plus the two sync command centers to stop and recommend the right owner through one shared protocol, removed the unused `agent` tool from the sync agents, and retired the orphaned `internal-agent-routing-engine` bundle from the live catalog.
- Removed `internal-router` and the paired `internal-agent-routing-engine` from the live canonical operational model, left the four direct owners as the only canonical lanes, defaulted ambiguous entry to `internal-planning-leader`, platform-enforced no hidden peer dispatch by setting the canonical owners to `disable-model-invocation: true`, and realigned the active contracts, references, and tests away from router-centric dispatch.
- Narrowed `.github/workflows/catalog-validation.yml` so it no longer repeats `_pre-commit` coverage: the workflow now runs the new `make catalog-lint` target for Bash syntax plus Python bytecode compilation, skips the duplicate YAML lint step, and leaves Markdown lint available as a manual target instead of failing the catalog-specific gate on long-standing repo-wide style debt.
- Expanded `.github/scripts/requirements.txt` so the locked `PyYAML==6.0.2` hashes cover the published CPython 3.13 source and wheel artifacts used by GitHub Actions Linux and local macOS installs, preventing `.github/scripts/run.sh` from failing on valid platform-specific downloads.
- Consolidated the repository pre-commit baseline onto `.github/workflows/_pre-commit.yml`, removed the duplicate `_terraform-pre-commit.yml` and `terraform-pre-commit.yml` workflows, and realigned the sync baseline, deprecation log, README, and sync tests to the single canonical workflow.
- Simplified `.github/workflows/_pre-commit.yml` so it no longer depends on the `inputs` context during `push` or `pull_request` runs, keeping the surviving workflow aligned with GitHub Actions context-availability rules.

## 2026-04-17

- Added reusable prompt files under `.github/prompts/` for planning kickoff, pre-mortem challenge, review kickoff, and sync planning so the repository now ships concrete prompt-file surfaces instead of an empty placeholder directory.
- Refreshed plan tracking under `tmp/done/superpowers/plans/` so completed plan work is mirrored outside the active plan files and the remaining plan sources can stay current-state only.
- Rebuilt `.github/INVENTORY.md` after the catalog refresh so support-only imported office skills are labeled explicitly in the generated inventory output.

## 2026-04-12

- Renamed the repository-root retained-learning ledger to `LESSONS_LEARNED.md`, then realigned the retained-learning contract, sync automation, and tests to use the new canonical path.
- Aligned `.pre-commit-config.yaml` and expanded `.editorconfig` with file-type defaults for Python, shell, Terraform/HCL, YAML, JSON/TOML, Markdown, Make, and local config files so the repo and synced consumers get a practical editor baseline without the formatter ping-pong that left `pre-commit` failing with no visible git diff.
- Expanded the cross-repository sync baseline to include `.editorconfig`, `.pre-commit-config.yaml`, and `.github/workflows/terraform-pre-commit.yml`, then updated the sync agent/skill contract and sync planner tests to keep that scope explicit and narrow.
- Renamed the workflow skill from `internal-cicd-workflow` to `internal-github-actions`, renamed `internal-github-composite-action` to `internal-github-action-composite`, and realigned the GitHub Actions instructions so the umbrella instruction is the family baseline while the composite instruction now carries only composite-specific delta guidance.
- Added a retained-learning governance contract: root `AGENTS.md` now defines repository-root `LESSONS_LEARNED.md` as a non-canonical ledger for durable lessons learned during completed tasks, `.github/copilot-instructions.md` projects the same behavior into native Copilot flows, `INTERNAL_CONTRACT.md` source-governs the invariant, and the new `LESSONS_LEARNED.md` file records retained lessons with canonical-owner pointers.
- Slimmed the retained-learning section in root `AGENTS.md` so the bridge keeps only strategic ownership and boundary language while `.github/copilot-instructions.md` remains the detailed operational projection.
- Expanded the retained-learning contract so `LESSONS_LEARNED.md` may also keep durable corrections to repeated or consequential misapplication of already-codified repository rules, then recorded the bridge-vs-projection lesson for `AGENTS.md` and `.github/copilot-instructions.md`.
- Restructured `LESSONS_LEARNED.md` into two tables so new or still-pending lessons stay separate from codified rules.
- Simplified `LESSONS_LEARNED.md` again so it now keeps only pending lessons; once a lesson is codified into a canonical owner, it is removed from the ledger instead of being duplicated there.

## 2026-04-11

- Tightened the Python skill split instead of collapsing it: clarified the shared baseline in `.github/instructions/internal-python.instructions.md`, sharpened `internal-python-project` around structured package and application boundaries, and expanded `internal-python-script` plus its layout reference to cover the repository-aligned toolkit pattern used under `.github/scripts/` with shared `lib/`, hash-locked `requirements.txt`, shared `run.sh`, root-level tests, and thin wrapper entrypoints.
- Renamed the sync engine skill from `.github/skills/internal-sync-global-copilot-configs-into-repo/` to `.github/skills/internal-agent-sync-global-copilot-configs-into-repo/`, then realigned the paired agent contract and skill invocation metadata to the new canonical skill name.
- Updated `.github/scripts/lib/internal_skills.py` so documented workflow outputs under `tmp/` are treated as virtual paths during internal-skill validation, then refreshed `.github/README.md` to match the live tracked agent catalog and current source-side script entrypoints.
- Consolidated the imported `.github/skills/antigravity-domain-driven-design/` guidance into the repository-owned `.github/skills/internal-ddd/` skill, then removed the imported DDD skill and the obsolete `.github/skills/internal-data-registry/` bundle from the live catalog while realigning source-catalog docs and audit notes.
- Replaced the imported `awesome-copilot-instructions.instructions.md` authoring guide with the repository-owned skill `.github/skills/internal-copilot-instructions-creator/`, then removed the imported instruction from the live catalog and realigned inventory, source-catalog summaries, and sync-managed imported-instruction references.
- Replaced the imported `awesome-copilot-oop-design-patterns` and `awesome-copilot-springboot` instructions with the repository-owned skills `.github/skills/internal-oop-design-patterns/` and `.github/skills/internal-java-spring-boot-development/`, slimmed `internal-java-project` to point Spring-specific work at the new skill, and realigned inventory and source-catalog docs so the removed `awesome-*` instruction files are no longer part of the live catalog.
- Strengthened `internal-critical-challenger` so the challenge lane now distinguishes hard constraints from assumed ones, applies a compact lateral-thinking challenge lens, and reports non-obvious reframes alongside failure modes; aligned the router, routing engine, operating-model engine, and agent selection guide so the expanded challenge contract is discoverable and routable.
- Closed the remaining behavior gap between `internal-critical-challenger` and the imported `awesome-copilot-critical-thinking` / `awesome-copilot-devils-advocate` agents by making non-assumption about user expertise explicit, enforcing one narrow objection or probing move per turn, and allowing the user to end the challenge flow directly into synthesis.
- Expanded `internal-critical-challenger` so it may persist its analysis when asked, defaulting retained challenge artifacts to `tmp/superpowers/` unless the user requests another path, and so implementation requests now explicitly redirect back to `internal-router` after first asking whether the current analysis should be saved.
- Added a narrow second-lane exception to the canonical operating model: `internal-critical-challenger` may now invoke `internal-router` as a parallel lane only when the user explicitly asks to keep the challenge lane active while opening an operational lane, with the router remaining the sole downstream routing authority.
- Removed `.github/instructions/awesome-copilot-copilot-sdk-python.instructions.md` from the live catalog and realigned `.github/INVENTORY.md`, `.github/README.md`, `.github/agents/internal-sync-external-resources.agent.md`, and `tmp/superpowers/2026-04-10-audit-catalogo-copilot.md` so the imported Python SDK instruction is no longer treated as active.

## 2026-04-10

- Added the provider skill rollout beyond AWS by creating repository-owned Azure, GCP, and GitHub skill families under `.github/skills/internal-{azure,gcp,github}-*`, keeping the AWS boundary model as the baseline with short adaptive strategic skills, separate organization/governance/operations lanes where justified, minimal `references/`, and `agents/openai.yaml` metadata for every new skill.
- Refreshed `.github/README.md` and `.github/INVENTORY.md` so the maintainer-facing catalog now matches the live provider-skill inventory and the current prompt, skill, and script counts on disk.

## 2026-04-07

- Updated the completion-report policy in `.github/copilot-instructions.md`, `.github/README.md`, and the sync agent and skill contract so synced target repositories now inherit a summary format that lists only the actually used agents, instructions, prompts, skills, and other resources, each with a short reason.

## 2026-04-06

- Externalized the exact path inventory into `.github/INVENTORY.md`, reduced root `AGENTS.md` to a bridge pointer, removed the current repository validator/test layer, and updated maintainer docs, templates, and governance text to stop depending on deleted validation assets and the removed `internal-agents-md-bridge` skill.
- Refactored the instruction architecture around rule ownership: root `AGENTS.md` is now the strategic entrypoint and precedence anchor, `.github/copilot-instructions.md` is the compact repo-wide Copilot projection, `INTERNAL_CONTRACT.md` now captures rebuild-safe invariants instead of deleted automation behavior, scoped Markdown guidance now projects the central English-by-default rule, and sync governance assets were updated to stop treating root `AGENTS.md` as a subordinate thin bridge.
- Slimmed `.github/copilot-instructions.md` by removing stack-owned Python template, script, Java, and Node guidance, and reduced `.github/instructions/internal-bash.instructions.md` to repo-local Bash additions so runtime-specific rules now stay with their matching instruction owners instead of the primary policy layer.
- Removed the source-side `.github/scripts/vendor/` wheelhouse assumption from `scripts/internal-python-runner.sh`, `scripts/internal-sync-copilot-configs.py`, and `tests/test_contract_runner.py` so repository-owned Python wrappers now install only from pinned `requirements.txt` and no longer sync local vendored libraries into consumer repositories.
- Added an explicit Python dependency policy to `.github/copilot-instructions.md` and `.github/instructions/internal-python.instructions.md`: the source of truth is the Python entrypoint plus its adjacent requirements lock file, with no local vendored libraries, no fallback mirrors, and no deprecation path unless the user explicitly requests an exception.
- Corrected `.github/README.md` so the maintained script inventory matches the files that actually exist on disk and no longer advertises a nonexistent `scripts/report-copilot-usage.sh` wrapper.
- Tightened the active non-README governance layer after the refactor: reduced root `AGENTS.md` to a thinner bridge, refreshed `.github/INVENTORY.md` to match the live prompt catalog, removed stale prompt/script/source-of-truth references from active governance assets, and aligned the cross-repository sync agent/skill with the files that actually exist on disk.

## 2026-04-05

- Added `scripts/internal_yaml.py` and reused it from both `internal-sync-copilot-configs.py` and `validate-copilot-customizations.py` so repository-owned Python automation now shares one YAML/frontmatter parser instead of duplicating parsing logic.
- Restored hash-locked Python dependency policy for repository-owned scripts: `scripts/requirements.txt` now carries the pinned `PyYAML` wheel hash and `internal-python-runner.sh` installs with `--require-hashes` without any fallback path.
- Removed the hash-detection fallback from `scripts/internal-python-runner.sh`, switched repository-owned Python launcher guidance to install directly from `requirements.txt`, and deleted the internal Python-policy clause that allowed a non-locked fallback path.
- Added `.github/scripts/requirements.txt` with a pinned `PyYAML` dependency and switched `internal-sync-copilot-configs.py` from bespoke YAML parsing to `PyYAML` for `repo-profiles.yml` and frontmatter handling in repository-owned scripts.
- Aligned the medium-task threshold wording between `internal-agent-routing-engine` and `internal-agent-operating-model-engine`, clarified in `agents/README.md` that `internal-router` is dispatch-only, and hardened `scripts/internal-python-runner.sh` with explicit command and virtual-environment checks.
- Enforced router-only delegation across `internal-router`, the four canonical operational agents, `internal-agent-operating-model-engine`, `internal-agent-development`, `INTERNAL_CONTRACT.md`, and the validator/tests so non-router agents now define boundaries and recommend owners instead of routing actively.
- Added `internal-python-runner.sh`, Bash wrappers for every executable repository Python entrypoint, explicit `PyYAML` requirements for `openai-skill-creator`, and wrapper-first invocation guidance across prompts, skills, scripts, security docs, and maintainer workflow references.
- Hardened `.github/scripts/validate-copilot-customizations.py`, `tests/test_contract_runner.py`, and `tests/test_validate_copilot_customizations.py` so canonical operational agents must point only to real canonical escalation targets, must not self-route, and stale retired-agent references are caught case-insensitively.
- Clarified `internal-router` and `internal-agent-routing-engine` so medium-confidence routing asks at most one targeted clarification question with two clear options before falling back to `internal-planning-leader`.
- Strengthened `.github/skills/internal-review-code/SKILL.md` with a standalone quick-start so the skill stays usable directly as a tactical review asset, not only as the review guard's engine.
- Refreshed `.github/README.md` so the maintainer-facing catalog now matches the live `internal-*`, `obra-*`, and imported support families, the canonical internal agent model, and the actual scripts and workflow present on disk after recent repository restructuring.

## 2026-04-04

- Added a mandatory end-of-operation completion report contract to `.github/copilot-instructions.md`, documented the same emoji-based `Outcome` / `Agents` / `Instructions` / `Skills` structure in `.github/README.md`, and kept root `AGENTS.md` on a thin bridge pointer to the detailed policy.
- Extended `INTERNAL_CONTRACT.md`, `tests/test_contract_runner.py`, `tests/test_validate_copilot_customizations.py`, and `.github/scripts/validate-copilot-customizations.py` so the completion-report contract is now source-governed and strict-validator enforced.
- Updated `internal-sync-external-resources`, `internal-sync-global-copilot-configs-into-repo`, and the sync skill workflow so completed sync runs must also end with the same completion-report categories and explicit unused-category explanations.
- Updated sync governance and `.github/scripts/internal-sync-copilot-configs.py` so retained sync plans now live under repository-root `tmp/` instead of `.github/`, and the tracking-plan flow creates `tmp/` automatically when it is missing.
- Updated `.github/copilot-instructions.md`, `.github/instructions/internal-python.instructions.md`, and `.github/skills/internal-python-script/SKILL.md` so new Python scripts must make an explicit stdlib-vs-library decision, prefer mature third-party packages when they clearly simplify the final code, and record that choice in a short dependency decision note before implementation.

## 2026-03-19

- Updated `.github/copilot-instructions.md`, `.github/instructions/python.instructions.md`, and `.github/prompts/tech-ai-python.prompt.md` so Python tasks now standardize on human-readable hash-locked `requirements.txt` files for external dependencies, clarify that the lock file should capture the full dependency closure, and treat third-party libraries as a recommendation only when they materially simplify the code.
- Updated `.github/prompts/tech-ai-python-script.prompt.md`, `.github/skills/tech-ai-script-python/SKILL.md`, and `.github/instructions/bash.instructions.md` so new standalone Python tools default to a self-contained folder with a `run.sh` launcher, add a local `requirements.txt` only when external packages are used, and bootstrap `.venv` plus locked dependency installation only when that file exists.

## 2026-03-13

- Updated `.pre-commit-config.yaml` to pin `pre-commit-hooks` `v6.0.0`, keep `pre-commit-terraform` explicitly annotated at `v1.105.0`, and move `shellcheck-py` to `v0.11.0.1`, adding inline release comments for each pinned revision.
- Updated `.github/workflows/github-validate-copilot-customizations.yml` to pin the runner to `ubuntu-24.04`, add `actions/setup-python` pinned by SHA for Python `3.14.3`, pin `pip` to `26.0.1`, and replace the unpinned `apt` shellcheck install with the pinned Python dependency set from `.github/tech-ai-requirements-dev.txt`.
- Annotated `.github/workflows/terraform-pre-commit.yml` image digest references with the corresponding `pre-commit-terraform` release version to make the SHA-based pin self-describing.
- Strengthened the Copilot baseline so Python guidance prefers hash-locked requirements, Terraform guidance pins external modules as well as providers, GitHub Actions guidance pins container images by digest, and Docker now has dedicated instruction/prompt/skill coverage across `AGENTS.md`, the sync planner, and validation tests.
- Removed `.github/workflows/github-validate-copilot-customizations.yml` from the source baseline and stopped the sync planner from recommending that workflow to consumer repositories.
- Updated `.github/scripts/internal-sync-copilot-configs.py` so the default VS Code PR description mode expected during consumer alignment is now `template` instead of `Copilot`.

## 2026-03-12

- Renamed the canonical PR prompt from `tech-ai-pr-description.prompt.md` / `TechAIPRDescription` to `tech-ai-pr-editor.prompt.md` / `TechAIPREditor`, and updated `AGENTS.md`, the validator, and review notes to use the new canonical name consistently.
- Updated `scripts/internal-sync-copilot-configs.py` and its tests so sync plans now delete manifest-managed files that were removed from the desired baseline, allowing canonical renames to cleanly remove deprecated managed assets in consumer repositories.

## 2026-03-11

- Updated `scripts/internal-sync-copilot-configs.py` so consumer sync now discovers new instructions from `applyTo`, automatically includes all portable consumer-facing agents, and merges consumer-facing prompt/skill capabilities declared in the source `AGENTS.md` preferred sections. This prevents newly added shared assets such as the PAIR analysis flow from being silently skipped in downstream repos.
- Updated `scripts/internal-sync-copilot-configs.py` and `tests/test_tech_ai_sync_copilot_configs.py` so consumer alignment now reports a target-side gap when `.vscode/settings.json` is missing or does not set `githubPullRequests.pullRequestDescription` to `Copilot`, making the VS Code PR-form Copilot dependency visible in sync reports.

## 2026-03-09

- Added the repo-only `TechAIRepoCopilotExtender` agent, prompt, and skill for creating consumer-repository `internal-*` Copilot assets without duplicating the shared baseline, and excluded the trio from consumer sync.
- Tightened `TechAIRepoCopilotExtender` so it must ground repo-local prompts, examples, schema snippets, and naming rules on concrete target files instead of generic remembered patterns.
- Deprecated `.github/scripts/bootstrap-copilot-config.sh` in favor of `.github/scripts/internal-sync-copilot-configs.py`, updated lifecycle docs, and made quickstart plus `.github/README.md` prefer sync-first alignment.
- Added source release metadata with root `VERSION`, contributor workflow documentation, and manifest provenance fields for source version and commit.
- Tightened consumer alignment: improved composite-action detection, enabled data-registry selection for JSON-heavy repositories, slimmed generated `AGENTS.md`, removed spurious `pytest` recommendations for repos without pytest tests, and added sync recommendations for missing Copilot validation workflows plus legacy source-only residues.
- Reduced source maintenance noise by trimming Dependabot ecosystems, updating the GitHub Actions checkout example, adding explicit `.github/` CODEOWNERS coverage, and documenting security-control enforcement status.
- Expanded validator and sync tests to cover new recommendation, rendering, provenance, and validation paths.

## 2026-03-08

- Updated the PR-writing prompt, skill, and agent guidance to derive required sections from the resolved repository PR template instead of hardcoding older headings such as `Security and Compliance` or `Related Links`.
- Updated `scripts/internal-sync-copilot-configs.py` and `scripts/validate-copilot-customizations.sh` so repository-owned prompt, skill, and agent assets outside the synced global baseline must use `internal-*` in both filenames and `name:` values, making internal customizations visibly distinct from synced `tech-ai-*` assets.
- Updated `scripts/internal-sync-copilot-configs.py` so target-only skill detection compares full relative paths instead of the shared `SKILL.md` filename, fixing missed unmanaged skill assets in consumer repositories.
- Expanded sync planning to audit unmanaged target-local instructions, prompts, skills, and agents for strict validation gaps and legacy alias drift, and added the new report section in both markdown and JSON outputs.
- Updated sync planning so legacy aliases such as `cs-*`, unprefixed prompt names, and legacy skill directories are reported even when the canonical family is outside the selected minimum baseline.
- Updated generated `AGENTS.md` inventory rendering and `.github/templates/AGENTS.template.md` so inventory reflects the desired managed baseline plus target-local Copilot assets already present in the consumer repository.
- Added source-side redundancy auditing to `scripts/internal-sync-copilot-configs.py`, including canonical asset inventory, legacy alias detection, triad role-overlap checks, and `AGENTS.md` inventory-repeat detection in both markdown and JSON reports.
- Refactored `agents/tech-ai-sync-global-copilot-configs-into-repo.agent.md`, `skills/tech-ai-sync-global-copilot-configs-into-repo/SKILL.md`, and `prompts/tech-ai-sync-global-copilot-configs-into-repo.prompt.md` so workflow detail lives in the skill while the agent and prompt stay thin.
- Simplified root `AGENTS.md` and `.github/templates/AGENTS.template.md` to keep asset paths in the inventory section only and remove descriptive prompt or skill catalogs.
- Expanded sync and validator tests to cover source audit behavior, slimmer AGENTS structure, and JSON report sections.
- Updated `agents/tech-ai-sync-global-copilot-configs-into-repo.agent.md`, `skills/tech-ai-sync-global-copilot-configs-into-repo/SKILL.md`, and `prompts/tech-ai-sync-global-copilot-configs-into-repo.prompt.md` so the sync workflow explicitly detects redundant legacy aliases before apply.
- Updated `scripts/internal-sync-copilot-configs.py` to recognize legacy `cs-*`, unprefixed prompt names, and legacy agent or skill aliases, report them as redundant target assets, and raise sync conflicts instead of creating duplicate canonical `tech-ai-*` assets.
- Updated `tests/test_tech_ai_sync_copilot_configs.py` to cover duplicate-alias detection and conflict behavior during sync planning.

## 2026-03-07

- Added repo-only global customization agents `TechAIStandardsRepoConfigBuilder` and `TechAIStandardsRepoConfigAuditor` for standards-authoring and final quality gates in this repository.
- Marked `TechAICustomizationAuditor` as a deprecated compatibility alias that now points to `TechAIStandardsRepoConfigAuditor`.
- Updated root `AGENTS.md`, agent catalog docs, sync exclusions, validator semantics, and tests to treat the `TechAIGlobal*` pair as repo-only standards agents.
- Added `.gitignore` coverage for Python caches/virtualenvs and macOS Finder artifacts so local validation runs stop creating noisy untracked files.
- Added canonical low-duplication script prompts: `prompts/tech-ai-bash-script.prompt.md` (`TechAIBashScript`) and `prompts/tech-ai-python-script.prompt.md` (`TechAIPythonScript`).
- Reduced the legacy `cs-*` and `script-*` Bash/Python prompts to thin compatibility aliases that now point to the canonical TechAI prompts.
- Updated `scripts/internal-sync-copilot-configs.py`, `AGENTS.md`, and tests to prefer the new `tech-ai-*` canonical script prompts.
- Reduced token overlap by trimming repository-specific catalog content out of `copilot-instructions.md` and keeping `AGENTS.md` as the single repository-specific source of truth.
- Normalized the `name:` frontmatter for the TechAI sync prompt and skill to `TechAISyncGlobalCopilotConfigsIntoRepo`.
- Renamed the remaining canonical `cs-*` prompt files to `tech-ai-*` and updated profile, AGENTS, sync, and test references accordingly.
- Removed the redundant `script-bash.prompt.md` and `script-python.prompt.md` alias prompts to keep one canonical script prompt per stack.

## 2026-03-06

- Added `agents/tech-ai-sync-global-copilot-configs-into-repo.agent.md`: `TechAISyncGlobalCopilotConfigsIntoRepo` for local repository analysis and conservative Copilot-core alignment.
- Added `prompts/tech-ai-sync-global-copilot-configs-into-repo.prompt.md` and `skills/tech-ai-sync-global-copilot-configs-into-repo/SKILL.md` for repeatable alignment workflows.
- Added `scripts/internal-sync-copilot-configs.py` plus `tests/test_tech_ai_sync_copilot_configs.py` for deterministic analysis, manifest-based sync planning, and reporting.
- Updated `AGENTS.md` with `TechAISyncGlobalCopilotConfigsIntoRepo` routing, inventory, and preferred asset references.
- Reduced `copilot-code-review-instructions.md` to a lighter-weight review protocol that delegates the detailed anti-pattern catalog to `skills/tech-ai-code-review/SKILL.md`.
- Updated `scripts/internal-sync-copilot-configs.py` to prefer canonical `cs-*` script prompts during consumer alignment, reducing prompt duplication and token footprint without removing legacy source assets.
- Added `.github/tech-ai-requirements-dev.txt`, CI pytest execution, `shellcheck` pre-commit coverage, and validator integration tests for stronger local and CI validation.

## 2026-03-04

- Added `skills/tech-ai-code-review/SKILL.md`: per-language anti-pattern catalogs with severity mappings and good-vs-bad examples.
- Added `prompts/cs-code-review.prompt.md`: on-demand strict code review prompt with configurable strictness.
- Added `agents/tech-ai-script-reviewer.agent.md`: exhaustive, nit-level code reviewer (`TechAIScriptReviewer`) for Python, Bash, and Terraform with review persona inspired by Martin Fowler, Raymond Hettinger, and Kelsey Hightower.
- Expanded `copilot-code-review-instructions.md` with Python/Bash/Terraform-specific check sections, `Nit` severity level, and escalation rules.
- Updated `AGENTS.md` with `TechAIScriptReviewer` routing, `code-review` skill, and `cs-code-review` prompt.

## 2026-02-28

- Renamed GitHub-related files to `github-*` prefix for consistency across agents, prompts, instructions, and workflows.

## 2026-02-07

- Added missing global Copilot instruction files for commit messages and code review.
- Added new instruction files: YAML, Markdown, Makefile, Scripts, Lambda.
- Added new skills: `terraform-module`, `cloud-policy`.
- Added `.github/README.md` and `AGENTS` template.
- Added custom agents: `Planner`, `Implementer`, `Reviewer`, `SecurityReviewer`, `WorkflowSupplyChain`, `TerraformGuardrails`, `IAMLeastPrivilege`.
- Added `.github/agents/README.md` with routing guidance.
- Hardened prompt/skill/instruction/agent validation and workflow checks.
- Added validator scope/mode support: `--scope root|all|repo=<name>` and `--mode strict|legacy-compatible`.
- Added validator JSON reporting support: `--report json --report-file <path>`.
- Added `repo-profiles.yml` for reusable high-level repository profiles.
- Added `security-baseline.md` and `DEPRECATION.md`.
- Added `instructions/composite-action.instructions.md` for reusable composite actions.
- Added `scripts/bootstrap-copilot-config.sh` for safe `.github` bootstrap and sync.
- Added `templates/copilot-quickstart.md` for portable onboarding.
- Added PR authoring assets: `prompts/tech-ai-pr-description.prompt.md` and `skills/tech-ai-pr-editor/SKILL.md`.
- Updated docs to be repository-agnostic and reusable across different tech stacks.
- Standardized script prompt wording to remove organization-specific terminology and keep language portable.
- Hardened validator frontmatter key detection for multiline YAML keys.
- Extended validator JSON output with per-finding details.
- Added `prompts/tech-ai-github-composite-action.prompt.md` and `skills/tech-ai-composite-action/SKILL.md`.
- Added `prompts/tech-ai-data-registry.prompt.md` and `skills/tech-ai-data-registry/SKILL.md`.
- Expanded `cloud-policy` skill with concrete AWS/Azure/GCP templates.
- Reduced duplication by moving Java/Node examples from instructions to skills.
- Reduced overlap in `scripts.instructions.md` to cross-cutting rules only.
- Added bootstrap hardening (`--include-workflows`, `--exclude`, `--exclude-file`, `.bootstrap-ignore` support).
- Added `.github/CODEOWNERS` baseline and expanded Dependabot ecosystems.
- Enriched instruction files: composite action safety, Lambda specificity, YAML schema hint, Markdown language policy, Makefile example.
- Replaced placeholder `AGENTS.md` with operational guidance tailored for consumer repositories.
