---
name: internal-tf
description: Use when Terraform/OpenTofu language-only HCL, including `.tf`, `.tfvars`, or `.tfvars.json` files, is the immediate concern. Route module architecture, state, plan or apply, provider operation, native `.tftest.hcl` tests, CI, scans, upgrades, and risk diagnosis to /internal-terraform.
---

# Terraform/OpenTofu Language

Make or propose the smallest valid HCL edit, and return its formatting or
validation result and a handoff for each operational concern. `internal-tf`
owns HCL shape, typed configuration, and readability, not the operational
meaning of the infrastructure.

## When to use

Use when the immediate deliverable is language-only Terraform/OpenTofu HCL:

- Edit or review `.tf`, `.tfvars`, or `.tfvars.json` files.
- Fix HCL syntax, blocks, attributes, labels, expressions, references,
  functions, conditionals, loops, or collection types and values.
- Define or revise variables, outputs, locals, or provider, data, resource, or
  `module` block syntax.
- Choose typed input contracts: type constraints, object attributes,
  `optional()`, `nullable`, `sensitive`, and validation blocks.
- Use or correct the configuration shape of `count`, `for_each`, `dynamic`,
  `depends_on`, `lifecycle`, `precondition`, `postcondition`, `check`, `moved`,
  `import`, or `removed`.
- Choose names, file layout, or block ordering, or apply two-space indentation,
  `snake_case` identifiers, or other formatting.
- Format or validate configuration without backend access, state, a plan, an
  apply, or a cloud operation.

## When not to use

Route these requests to `/internal-terraform`. Do not write the routed work here,
such as test code or a test, plan, or apply command, not even as a draft:

- **Native tests:** `.tftest.hcl` or `.tftest.json` files, `run` and its `assert`
  blocks, mock providers, or `terraform test`/`tofu test`.
- **Module architecture:** choosing module boundaries, migrating an interface or
  its consumers, or protecting resource identity. The syntax of a `module`,
  `moved`, `import`, or `removed` block stays here.
- **Operations:** state, drift, plan/apply, provider operation, cloud topology,
  CI, scans, upgrades, recovery, or risk diagnosis.

If a request crosses this boundary, return the language finding with the files
and constructs in scope, and route the remaining work to `/internal-terraform`.
For a language-only task, load only language guidance.

## Rules for every edit or review

- Variables must have an explicit `description` and `type` unless the target
  repository has a documented exception.
- Outputs must have a `description` and expose stable values rather than whole
  provider objects.
- Keep variable validation close to the variable it constrains.
- Prefer interpolation when it makes a composed HCL string easier to read,
  such as `"${var.prefix}-${var.environment}-api"`. Use `var.name` for a single
  reference, not `"${var.name}"`. This preference applies only to HCL.
- Preserve existing module input and output names when the task is language-only.
- Keep environment-specific values in the established `.tfvars` layout.
- Keep secrets out of committed configuration. If the repository has an approved
  secret-management pattern for that file, commit only encrypted values or
  references, never plaintext.
- If a language feature has a version floor, state the floor and the
  Terraform/OpenTofu runtime and version in use.
- Derive provider schemas and cloud behavior from provider documentation or
  validation output, not from HCL syntax alone.

## Workflow

Change as little as possible, then prove it locally.

1. Name the files and configuration constructs in scope.
2. Load each reference whose condition matches:
   - If you review HCL, typed-interface, or file-level readability mistakes, read
     [`references/common-mistakes.md`](references/common-mistakes.md).
   - If you choose the default root file or environment layout, read
     [`references/structure-standard.md`](references/structure-standard.md).
   - If a minimal typed HCL example is useful, read
     [`references/template-examples.md`](references/template-examples.md).
3. Make the smallest valid edit. If the user asks for a review or an answer,
   propose the edit instead.
4. Validate inside the local boundary below.
5. Return the output contract.

## Validation

The local validation boundary is:

```bash
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
```

Success is exit code 0. If a command cannot run, state the gap. If it fails, fix
only what the request covers or your edit caused, and report the rest. Use the
`tofu` equivalents when the repository standardizes on OpenTofu.

`init -backend=false` installs providers without configuring a backend, so it
reads no remote state and needs no cloud credentials. If
`.terraform/terraform.tfstate` exists, the command can use that earlier backend:
skip it, run the other two, and state the gap. After `validate`, undo only the
`init` changes to `.terraform.lock.hcl`. Route a new provider's lock entry to
`/internal-terraform`.

`terraform validate` does not check the values in `.tfvars` or `.tfvars.json`
files, and `fmt` skips `.tfvars.json`. State this gap if the change touches those
values.

If validation needs backend access, state inspection, a plan, an apply,
credentials, native test execution, CI behavior, or a cloud operation, hand that
part to `/internal-terraform`.

## Output contract

Return:

1. The language or HCL assumption that controls the answer.
2. The exact configuration construct or interface being changed.
3. The smallest valid edit, preserving local layout and contracts.
4. The focused formatting or validation result.
5. A handoff to `/internal-terraform` when the remaining issue is operational,
   test-related, or provider-specific.

**Complete when:** the edit is the smallest valid change, the validation
boundary above was run or its gap is stated, and every out-of-boundary concern
is handed to `/internal-terraform`.
