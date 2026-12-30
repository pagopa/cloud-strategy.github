# Operational Validation Overlay

Use this reference only when `/internal-terraform` selects an operational,
mixed, testing, CI, provider, state, recovery, or infrastructure-diagnosis
branch. It supplies gates and corrections that `antonbabenko-terraform-skill`
lacks; that skill remains authoritative for unoverridden Terraform/OpenTofu
operational depth.

## Root Runner and CI Reachability

Use `terraform plan` and `terraform apply` as the operator entrypoints in local
and CI workflows (`tofu plan` and `tofu apply` for OpenTofu). Do not introduce a
wrapper or separately invoked script for ordinary orchestration.

Prefer native resources and data sources. Use a Terraform-invoked helper, such
as `local-exec`, only when native constructs cannot meet the need. An apply-time
helper cannot supply a value needed at plan time. Document the helper's side
effects, how it surfaces errors, and what happens on retries after partial or
failed execution.

Document bootstrap and other prerequisites separately from ordinary execution.
For every new or changed root, verify that the documented local command executes
the root with its documented inputs and prerequisites. Do not add arguments or
variables just to pass the check. Verify that the matching CI trigger reaches
the same native entrypoint for that root. If the exact operation is unsafe or
not authorized, run the closest safe, non-mutating check and state what remains
unproven. When local or CI evidence is missing, report the gap rather than
claiming production readiness.

## Native Test Authority

Native `.tftest.hcl`, `.tftest.json`, `terraform test`, or `tofu test` behavior is
authoritative for Terraform/OpenTofu semantics when the native runner can
observe it. Python or another external-language check must not replace native
resource, module, provider, plan, or assertion checks. A repository-specific
static contract is allowed only when no native equivalent exists and its
cross-boundary purpose is recorded.

Mock and override values accept partial objects; the runner fills omitted
attributes with generated values: random strings, `0`, `false`, and empty
collections. Set every attribute the configuration parses, such as resource IDs,
and omit the rest. An `override_data` whose target
instance is outside the run's scope is a silent no-op.

If a plan-time filter depends on unknown values under a mock provider, the test
may need `command = apply`, or `override_during = plan` in `mock_provider` if
plan-time mock values fit the test. Check support in the selected Terraform
version; neither option fixes every unknown-value error. See the
[mock timing documentation](https://developer.hashicorp.com/terraform/language/tests/mocking).

For resources inside a child module, root-test assertions must use the child's
outputs, or select the child itself as the module under test. See the
[test module documentation](https://developer.hashicorp.com/terraform/language/tests#modules).

A negative run passes when any check on its `expect_failures` target fails.
Prove that each negative run trips its intended check: disable the other
checks on the same target once, or give each check its own checkable object.

## Provider and Import Guard Gates

Provider lockfile evidence and live adoption or apply guards are operational
concerns. Keep them in this conditional branch and do not preload them for a
language-only request. Do not infer provider or cloud behavior from HCL shape.

If a change affects resource lifecycle, verify the affected create, update,
removal, and replacement paths against the selected provider's behavior. State
which actions the plan reports and which effects it cannot establish, such as
remote cleanup or effects on dependent objects. Report provider effects that
still need an authorized run.

When Terraform provider hooks are consumed across platforms, re-lock every
platform used by the local runner and CI. A lockfile generated on only one
platform is not sufficient evidence for a cross-platform hook.

Before a live GitHub or Terraform adoption or apply, require executable,
fail-closed guards that keep live management disabled by default, reject
`apply` without an explicit live flag, and block plans that would create an
existing `github_repository` before import. The guard must also fail closed
when identity, ownership, authority, or recovery facts are missing or
ambiguous. Stop rather than guessing or silently mutating live resources.

## Plan Delta Interpretation

A non-empty plan is not evidence of a defect in the repository. Two readings
compete:

- **The configuration is wrong.** Only this case is closed by a repository
  change.
- **The configuration is right and the live objects have diverged from it.** This
  case is common. Editing correct configuration to make the delta disappear
  converts an expected divergence into a real defect.

The first reading is the usual assumption, and it is the one worth distrusting.
Two observations can point to the second reading:

- An allowlist, plan checker, or migration script that already tolerates the
  difference is a prior judgment that the divergence was expected.
- A field that records provenance, a timestamp, or a generated label tends to
  differ across every managed object at once.

If the evidence supports neither reading, report the delta as undecided rather
than choosing the cheaper one. Once the evidence supports one reading, route the
reconciliation mechanics to `/antonbabenko-terraform-skill`.

## Handoff

State the selected primary owner, the overlay gate being applied,
the evidence context, and the narrowest validation.
`antonbabenko-terraform-skill` remains the owner of general Terraform/OpenTofu
provider procedures and operational depth.
