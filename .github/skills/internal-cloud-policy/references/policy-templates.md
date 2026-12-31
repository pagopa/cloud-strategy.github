# Cloud Policy Templates

## AWS SCP — Region restriction

Global services answer from one Region, often `us-east-1`. `NotAction` keeps
them reachable. Add the other
[global services](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_examples_aws_deny-requested-region.html)
that you use.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyUnapprovedRegions",
      "Effect": "Deny",
      "NotAction": [
        "budgets:*",
        "cloudfront:*",
        "iam:*",
        "organizations:*",
        "route53:*",
        "sts:*",
        "support:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": ["eu-south-1", "eu-west-1"]
        }
      }
    }
  ]
}
```

## AWS SCP — Require SSE-KMS for S3 uploads

S3 already encrypts every new object. This SCP requires SSE-KMS in general
purpose buckets. Each upload must send the encryption header, even if the bucket
default is SSE-KMS, because `StringNotEquals` also matches a missing key.
Directory buckets need a separate rule, because they authorize uploads with
`s3express:CreateSession`.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyS3UploadsWithoutSseKms",
      "Effect": "Deny",
      "Action": "s3:PutObject",
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms"
        }
      }
    }
  ]
}
```

## AWS SCP — Tag enforcement

`ec2:RunInstances` also authorizes the image, subnet, and security group, which
never carry the request tag. Name only the resources that the call creates.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyMissingCostCenter",
      "Effect": "Deny",
      "Action": [
        "ec2:RunInstances",
        "rds:CreateDBInstance",
        "lambda:CreateFunction"
      ],
      "Resource": [
        "arn:aws:ec2:*:*:instance/*",
        "arn:aws:rds:*:*:db:*",
        "arn:aws:lambda:*:*:function:*"
      ],
      "Condition": {
        "Null": {
          "aws:RequestTag/CostCenter": "true"
        }
      }
    }
  ]
}
```

## AWS SCP — Essential service exemptions

In every blanket deny SCP, list `iam:*`, `organizations:*`, `support:*`, `sts:*`,
and `budgets:*` in the `NotAction` of the Deny statement, as in the region
restriction above. A separate `Allow` statement exempts nothing, because an
explicit Deny always wins.

## Azure Policy — Deny public IP addresses

```json
{
  "properties": {
    "displayName": "Deny public IP addresses",
    "description": "Prevents creation of public IP addresses",
    "mode": "All",
    "policyRule": {
      "if": {
        "field": "type",
        "equals": "Microsoft.Network/publicIPAddresses"
      },
      "then": {
        "effect": "deny"
      }
    }
  }
}
```

## Azure Policy — Enforce allowed locations

`Indexed` mode skips resource types without a location, and also resource groups.
Assign the built-in `Allowed locations for resource groups` policy for those.

```json
{
  "properties": {
    "displayName": "Allowed locations",
    "description": "Restrict resource creation to approved regions",
    "mode": "Indexed",
    "parameters": {
      "allowedLocations": {
        "type": "Array",
        "metadata": { "displayName": "Allowed locations" },
        "defaultValue": ["westeurope", "northeurope"]
      }
    },
    "policyRule": {
      "if": {
        "allOf": [
          { "field": "location", "notIn": "[parameters('allowedLocations')]" },
          { "field": "location", "notEquals": "global" }
        ]
      },
      "then": {
        "effect": "deny"
      }
    }
  }
}
```

## Azure Policy — Audit unencrypted storage

```json
{
  "properties": {
    "displayName": "Audit storage accounts without encryption",
    "mode": "All",
    "policyRule": {
      "if": {
        "allOf": [
          { "field": "type", "equals": "Microsoft.Storage/storageAccounts" },
          { "field": "Microsoft.Storage/storageAccounts/encryption.services.blob.enabled", "notEquals": true }
        ]
      },
      "then": {
        "effect": "audit"
      }
    }
  }
}
```

## GCP Org Policy — Disable SA key creation (Terraform)

```hcl
resource "google_org_policy_policy" "disable_sa_key_creation" {
  name   = "organizations/${var.org_id}/policies/iam.disableServiceAccountKeyCreation"
  parent = "organizations/${var.org_id}"
  spec {
    rules { enforce = true }
  }
}
```

## GCP Org Policy — Restrict resource locations (Terraform)

```hcl
resource "google_org_policy_policy" "restrict_locations" {
  name   = "organizations/${var.org_id}/policies/gcp.resourceLocations"
  parent = "organizations/${var.org_id}"
  spec {
    rules {
      values {
        allowed_values = ["in:eu-locations"]
      }
    }
  }
}
```

## GCP Org Policy — Require OS Login (Terraform)

```hcl
resource "google_org_policy_policy" "require_os_login" {
  name   = "organizations/${var.org_id}/policies/compute.requireOsLogin"
  parent = "organizations/${var.org_id}"
  spec {
    rules { enforce = true }
  }
}
```

## Rollout checklist

1. **Draft** → write the policy definition.
2. **Review** → peer review with platform/security team.
3. **Test** → deploy to non-production scope (test OU / sandbox subscription / test folder).
4. **Monitor** → verify expected behavior in CloudTrail / Activity Log / Cloud Audit Logs.
5. **Promote** → apply to production scope.
6. **Document** → record rollback path and owner.
