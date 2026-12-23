# AWS Identity Center Import Adapter

Use this reference only after `/internal-terraform` hands off an approved
import and the generic import orchestrator selects the AWS Identity Center
adapter. The consumer runner must supply an explicit `AWS_PROFILE`, expected
AWS account ID, Identity Center API region, scope, and ownership evidence.
These values are independent of Terraform backend region, provider alias, and
state scope; none may be inferred.

## Bundled lookup script

`scripts/resolve-aws-identity-center-import.sh` implements the lookup below. It
is an executable, not a sourced adapter: the consumer's `resolve_import_record`
function sends it one manifest record on standard input and returns its output.

- **Environment:** `AWS_PROFILE`, `EXPECTED_AWS_ACCOUNT_ID`, and
  `IDENTITY_CENTER_REGION`. All three are required.
- **Supported `resource_kind`:** `identitystore_group` and
  `identitystore_group_membership`. A user is only looked up to resolve a
  membership; there is no user import.
- **Required `lookup` fields:** `display_name` for the group, plus `user_name`
  for a membership.
- **Additional `lookup` fields for `hcl` mode:** `to`, `provider_alias`, and
  `key`. `key` defaults to the group display name, so two memberships of one group
  collide without an explicit `key`.
- **Result:** exit code 0 prints `canonical_id` and `import_id`. Exit code 1
  prints a `status` and a `reason`, and no ID. A failed AWS call prints
  `aws_error`, even when the group, user, or membership does not exist.

In `script` mode, the runner reads the printed `status` only if
`resolve_import_record` returns 0; otherwise it reports `terraform_error`. In
`hcl` mode, and in the identity checks around a live apply, a non-zero code or any
`status` stops the run.

## Identity and lookup contract

Before any lookup, verify the explicit profile and region are present and run:

```text
aws sts get-caller-identity
```

Require the returned account to equal the expected account. Then enumerate
instances with the current service namespace:

```text
aws sso-admin list-instances
```

Require exactly one selected Identity Center instance and identity store. The
AWS CLI service is `sso-admin`; `ssoadmin` is not a valid substitute for this
adapter contract.

For a group, call `identitystore get-group-id` with JSON document input using
`displayName`, and emit the canonical import identity
`identity_store_id/group_id`. For a user, call `identitystore get-user-id`
with JSON document input using `userName`. For a membership, call
`identitystore get-group-membership-id` with `MemberId` set to
`UserId=<user_id>`, and emit `identity_store_id/membership_id`.

Do not use deprecated list-based group or user filters,
`list-group-memberships`, or response fallbacks such as `.Memberships` and
`.GroupMemberships`. Stop without an ID on no result, multiple results, an
incomplete response, an AWS error, an unexpected account, or an unsupported
`resource_kind`.

## Evidence separation

The AWS profile and account identify the caller; the Identity Center API region
and identity store identify the lookup service; the Terraform backend region
and state scope identify remote state; and the provider alias identifies the
Terraform provider configuration. Scope, ownership, and mutation authority are
separate evidence fields. A resolver result is usable only when one canonical
expected identity is proven across these boundaries.
