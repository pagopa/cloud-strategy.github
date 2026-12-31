import json
import re
from fnmatch import fnmatchcase
from pathlib import Path

import pytest

TEMPLATES = (
    Path(__file__).resolve().parents[1] / "references/policy-templates.md"
).read_text(encoding="utf-8")
POLICIES = [
    json.loads(body)
    for body in re.findall(r"^```json\n(.*?)^```$", TEMPLATES, re.DOTALL | re.MULTILINE)
]
TAG = "aws:RequestTag/CostCenter"
SSE = "s3:x-amz-server-side-encryption"


def scp_with(key: str) -> dict:
    return next(
        policy
        for policy in POLICIES
        if key in json.dumps(policy.get("Statement", [{}])[0].get("Condition"))
    )


def as_list(value: str | list[str]) -> list[str]:
    return [value] if isinstance(value, str) else value


def condition_holds(
    operator: str, key: str, expected: str | list[str], context: dict
) -> bool:
    if operator == "Null":
        return (key not in context) == (expected == "true")
    assert operator == "StringNotEquals"
    return context.get(key) not in as_list(expected)


def denied(policy: dict, action: str, resource: str, context: dict) -> bool:
    for statement in policy["Statement"]:
        exempt = "NotAction" in statement
        patterns = as_list(statement["NotAction" if exempt else "Action"])
        if (
            statement["Effect"] == "Deny"
            and any(fnmatchcase(action, item) for item in patterns) != exempt
            and any(fnmatchcase(resource, r) for r in as_list(statement["Resource"]))
            and all(
                condition_holds(operator, key, expected, context)
                for operator, keys in statement["Condition"].items()
                for key, expected in keys.items()
            )
        ):
            return True
    return False


@pytest.mark.parametrize(
    ("action", "region", "expected"),
    [
        ("iam:CreateRole", "us-east-1", False),
        ("support:CreateCase", "us-east-1", False),
        ("route53:CreateHostedZone", "us-east-1", False),
        ("cloudfront:CreateDistribution", "us-east-1", False),
        ("organizations:CreateAccount", "us-east-1", False),
        ("sts:AssumeRole", "us-east-1", False),
        ("budgets:ViewBudget", "us-east-1", False),
        ("s3:CreateBucket", "us-east-1", True),
        ("ec2:RunInstances", "us-east-1", True),
        ("ec2:RunInstances", "eu-south-1", False),
    ],
)
def test_region_scp_keeps_global_services(
    action: str, region: str, expected: bool
) -> None:
    policy = scp_with("aws:RequestedRegion")

    assert denied(policy, action, "*", {"aws:RequestedRegion": region}) is expected


@pytest.mark.parametrize(("tags", "expected"), [({TAG: "cc1"}, False), ({}, True)])
def test_tag_scp_denies_only_untagged_launch(tags: dict, expected: bool) -> None:
    # EC2 authorizes each resource, and only the instance carries the request tag.
    launch = {
        "arn:aws:ec2:eu-west-1:111122223333:instance/*": tags,
        "arn:aws:ec2:eu-west-1::image/ami-1": {},
        "arn:aws:ec2:eu-west-1:111122223333:subnet/subnet-1": {},
    }
    policy = scp_with(TAG)

    assert (
        any(denied(policy, "ec2:RunInstances", arn, ctx) for arn, ctx in launch.items())
        is expected
    )


@pytest.mark.parametrize(
    ("action", "resource"),
    [
        ("rds:CreateDBInstance", "arn:aws:rds:eu-west-1:111122223333:db:orders"),
        ("lambda:CreateFunction", "arn:aws:lambda:eu-west-1:111122223333:function:api"),
    ],
)
def test_tag_scp_covers_databases_and_functions(action: str, resource: str) -> None:
    policy = scp_with(TAG)

    assert denied(policy, action, resource, {})
    assert not denied(policy, action, resource, {TAG: "cc1"})


@pytest.mark.parametrize(
    ("headers", "expected"),
    [({SSE: "aws:kms"}, False), ({SSE: "AES256"}, True), ({}, True)],
)
def test_s3_scp_requires_the_sse_kms_header(headers: dict, expected: bool) -> None:
    policy = scp_with(SSE)

    assert denied(policy, "s3:PutObject", "arn:aws:s3:::b/k", headers) is expected


def azure_matches(rule: dict, resource: dict, allowed: list[str]) -> bool:
    if "allOf" in rule:
        return all(azure_matches(item, resource, allowed) for item in rule["allOf"])
    if "not" in rule:
        return not azure_matches(rule["not"], resource, allowed)
    actual = resource.get(rule["field"])
    if "notEquals" in rule:
        return actual != rule["notEquals"]
    if "in" in rule:
        assert rule["in"] == "[parameters('allowedLocations')]"
        return actual in allowed
    assert rule["notIn"] == "[parameters('allowedLocations')]"
    return actual not in allowed


@pytest.mark.parametrize(
    ("resource", "expected"),
    [
        ({"location": "westeurope"}, False),
        ({"location": "eastus"}, True),
        ({"location": "global"}, False),
        ({}, False),
    ],
)
def test_azure_locations_skip_resources_without_a_region(
    resource: dict, expected: bool
) -> None:
    policy = next(
        item["properties"]
        for item in POLICIES
        if "allowedLocations" in item.get("properties", {}).get("parameters", {})
    )
    allowed = policy["parameters"]["allowedLocations"]["defaultValue"]
    evaluated = policy["mode"] == "All" or "location" in resource
    assert policy["policyRule"]["then"]["effect"] == "deny"

    assert (
        evaluated and azure_matches(policy["policyRule"]["if"], resource, allowed)
    ) is expected
