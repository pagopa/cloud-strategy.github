from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

BUNDLE_ROOT = Path(__file__).resolve().parents[1]
RUNNER = BUNDLE_ROOT / "scripts/import-manifest-runner.sh"


MakeHclConsumer = Callable[..., tuple[Path, Path, Path, Path]]
RunHcl = Callable[..., subprocess.CompletedProcess[str]]
WriteExecutable = Callable[[Path, str], Path]
WriteManifest = Callable[[Path, list[dict[str, object]]], Path]
HandoffPayload = Callable[..., dict[str, object]]


@pytest.fixture(scope="session")
def make_hcl_consumer(write_executable: WriteExecutable) -> MakeHclConsumer:
    def _make(
        tmp_path: Path, *, state_identity: str | None = None, plan_fails: bool = False
    ) -> tuple[Path, Path, Path, Path]:
        return _build_hcl_consumer(
            tmp_path,
            write_executable,
            state_identity=state_identity,
            plan_fails=plan_fails,
        )

    return _make


@pytest.fixture(scope="session")
def run_hcl(handoff_payload: HandoffPayload) -> RunHcl:
    def _run(manifest: Path, **kwargs: object) -> subprocess.CompletedProcess[str]:
        return _invoke_hcl(manifest, handoff_payload=handoff_payload, **kwargs)  # type: ignore[arg-type]

    return _run


def _build_hcl_consumer(
    tmp_path: Path,
    write_executable: WriteExecutable,
    *,
    state_identity: str | None = None,
    plan_fails: bool = False,
) -> tuple[Path, Path, Path, Path]:
    root = tmp_path / "consumer"
    root.mkdir()
    state_file = root / "state.tsv"
    calls_file = root / "calls.log"
    applied_marker = root / "applied"
    if state_identity:
        state_file.write_text(
            f'interop\taws_identitystore_group.groups["existing"]\t{state_identity}\n',
            encoding="utf-8",
        )
    else:
        state_file.write_text("", encoding="utf-8")
    write_executable(
        root / "terraform.sh",
        f"#!/usr/bin/env bash\nset -eu\nprintf '%s\\n' \"$*\" >> {calls_file!s}\n",
    )
    runner_adapter = tmp_path / "runner-adapter.sh"
    write_executable(
        runner_adapter,
        "runner_preflight() { return 0; }\n"
        "runner_state_identity() {\n"
        '  if [[ "$2" == \'aws_identitystore_group.groups["existing"]\' ]]; then\n'
        "    printf '%s\\n' 'store-1/group-existing'; return 0\n"
        "  fi\n"
        f"  if [[ -f {applied_marker!s} ]]; then printf '%s\\n' 'store-1/group-new'; return 0; fi\n"
        "  return 3\n"
        "}\n"
        "runner_import() { return 0; }\n"
        + (
            "runner_plan() { return 9; }\n"
            if plan_fails
            else "runner_plan() { return 0; }\n"
        )
        + "runner_plan_has_create() { return 1; }\n"
        + "runner_destination_exists() { return 0; }\n"
        + "runner_plan_json() { printf '%s\\n' '{\"resource_changes\":[]}'; }\n"
        + "runner_plan_saved() {\n"
        + "  printf '%s' 'saved-plan' > \"$4\"\n"
        + '  actions="$(jq -cs \'map(if .disposition == "moved_candidate" then {address:.move.to,action:"moved",from:.move.from,to:.move.to} else {address,action:"import"} end)\' "$5")"\n'
        + '  printf \'{"actions":%s}\\n\' "$actions"\n'
        + "}\n"
        + "runner_apply_saved() { touch "
        + str(applied_marker)
        + "; }\n"
        "runner_apply() { touch " + str(applied_marker) + "; }\n",
    )
    resource_adapter = tmp_path / "resource-adapter.sh"
    write_executable(
        resource_adapter,
        "resolve_import_record() {\n"
        "  jq -c '{canonical_id: .lookup.canonical_id, import_id: .lookup.import_id, key: .lookup.key, to: .lookup.to, provider: .lookup.provider}' <<< \"$1\"\n"
        "}\n",
    )
    return root, runner_adapter, resource_adapter, calls_file


def _invoke_hcl(
    manifest: Path,
    *,
    handoff_payload: HandoffPayload,
    root: Path,
    runner_adapter: Path,
    resource_adapter: Path,
    scope: str | None = "interop",
    decision: str = "assess",
    extra: tuple[str, ...] = (),
    handoff_overrides: dict[str, object] | None = None,
) -> subprocess.CompletedProcess[str]:
    handoff = root / "handoff.json"
    payload = handoff_payload(root, "hcl", decision, **(handoff_overrides or {}))
    handoff.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    args = [
        str(RUNNER),
        "--manifest",
        str(manifest),
        "--mode=hcl",
        "--root",
        str(root),
        "--runner-adapter",
        str(runner_adapter),
        "--resource-adapter",
        str(resource_adapter),
        "--handoff",
        str(handoff),
    ]
    if scope is not None:
        args.extend(["--scope", scope])
    args.extend(extra)
    env = os.environ.copy()
    env["APPLIED_MARKER"] = str(root / "applied")
    return subprocess.run(
        args, cwd=BUNDLE_ROOT, env=env, text=True, capture_output=True, check=False
    )


def _group_record(
    address: str, key: str, canonical: str, scope: str = "interop"
) -> dict[str, object]:
    return {
        "scope": scope,
        "address": address,
        "resource_kind": "identitystore_group",
        "lookup": {
            "canonical_id": canonical,
            "import_id": canonical,
            "key": key,
            "to": "aws_identitystore_group.groups[each.key]",
            "provider": "aws.identity_center",
        },
        "disposition": "import_candidate",
    }


def _moved_record() -> dict[str, object]:
    return {
        **_group_record("resource.new", "moved", "store-1/group-moved"),
        "disposition": "moved_candidate",
        "move": {
            "from": "resource.old",
            "to": "resource.new",
            "canonical_id": "store-1/group-moved",
            "state_lineage": "lineage-1",
            "collision_free": True,
            "remote_mutation": False,
        },
    }


def _statuses(result: subprocess.CompletedProcess[str]) -> list[tuple[str, str, str]]:
    records = [
        json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")
    ]
    return [(item["address"], item["status"], item["reason"]) for item in records]


def _summary(*, imported: int, skipped: int, not_found: int) -> list[str]:
    return [
        f"Imported: {imported}",
        f"Skipped already managed: {skipped}",
        f"Not found: {not_found}",
        "Ambiguous: 0",
        "AWS errors: 0",
        "Terraform errors: 0",
    ]


def test_hcl_assessment_reports_every_record_and_ends_with_counts(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    existing = 'aws_identitystore_group.groups["existing"]'
    new = 'aws_identitystore_group.groups["new"]'
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            _group_record(existing, "existing", "store-1/group-existing"),
            _group_record(new, "new", "store-1/group-new"),
            _moved_record(),
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )

    assert result.returncode == 0
    assert _statuses(result) == [
        (existing, "skipped_already_managed", "state identity matches"),
        (new, "not_found", "Dry-run candidate; no import performed"),
        (
            "resource.new",
            "excluded_by_disposition",
            "moved candidate requires live state migration",
        ),
    ]
    assert result.stdout.splitlines()[-6:] == _summary(
        imported=0, skipped=1, not_found=1
    )


def test_hcl_live_reports_managed_records_and_ends_with_counts(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    existing = 'aws_identitystore_group.groups["existing"]'
    new = 'aws_identitystore_group.groups["new"]'
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            _group_record(existing, "existing", "store-1/group-existing"),
            _group_record(new, "new", "store-1/group-new"),
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode == 0
    assert _statuses(result) == [
        (existing, "skipped_already_managed", "state identity matches"),
        (new, "imported", "exact saved-plan apply verified"),
    ]
    assert result.stdout.splitlines()[-6:] == _summary(
        imported=1, skipped=1, not_found=0
    )


def test_hcl_generates_one_scoped_adapter_owned_for_each_import(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, calls_file = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            _group_record(
                'aws_identitystore_group.groups["new"]', "new", "store-1/group-new"
            ),
            _group_record(
                'aws_identitystore_group.groups["other"]',
                "other",
                "store-1/group-other",
                scope="other",
            ),
        ],
    )
    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )
    assert result.returncode == 0
    generated = (root / "imports.generated.tf").read_text(encoding="utf-8")
    assert '"store-1/group-new"' in generated
    assert "aws_identitystore_group.groups[each.key]" in generated
    assert "aws.identity_center" in generated
    assert 'groups["new"]' not in generated
    assert "store-1/group-other" not in generated
    assert not calls_file.exists()


def test_hcl_excludes_state_confirmed_addresses(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(
        tmp_path, state_identity="store-1/group-existing"
    )
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            _group_record(
                'aws_identitystore_group.groups["existing"]',
                "existing",
                "store-1/group-existing",
            ),
            _group_record(
                'aws_identitystore_group.groups["new"]', "new", "store-1/group-new"
            ),
        ],
    )
    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )
    assert result.returncode == 0
    generated = (root / "imports.generated.tf").read_text(encoding="utf-8")
    assert "group-existing" not in generated
    assert "group-new" in generated


def test_hcl_assessment_defers_absent_create(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            {
                **_group_record("aws.future", "future", "store-1/group-future"),
                "disposition": "absent_create",
            },
            _group_record("aws.new", "new", "store-1/group-new"),
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )

    assert result.returncode == 0
    assert '"status":"excluded_by_disposition"' in result.stdout
    generated = (root / "imports.generated.tf").read_text(encoding="utf-8")
    assert "group-future" not in generated
    assert "group-new" in generated


@pytest.mark.parametrize(
    "disposition",
    [
        "absent_create",
        "collision",
        "disputed_ownership",
        "ambiguous_live_identity",
        "unsupported_capability",
    ],
)
def test_hcl_assessment_excludes_non_adoption_records_without_generation(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
    disposition: str,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            {
                "scope": "interop",
                "address": "aws.collision",
                "resource_kind": "identitystore_group",
                "lookup": {},
                "disposition": disposition,
            }
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )

    assert result.returncode == 0
    assert '"status":"excluded_by_disposition"' in result.stdout
    assert not (root / "imports.generated.tf").exists()


def test_hcl_requires_one_selected_scope(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )
    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        scope=None,
    )
    assert result.returncode != 0
    assert "exactly one scope" in result.stderr


def test_hcl_rejects_selected_scope_not_authorized_by_handoff(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        scope="other",
    )

    assert result.returncode != 0
    assert "scope" in result.stderr


def test_hcl_requires_verified_configuration_destination(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    runner_adapter.write_text(
        runner_adapter.read_text(encoding="utf-8")
        + "runner_destination_exists() { return 1; }\n",
        encoding="utf-8",
    )
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )

    assert result.returncode != 0
    assert "configuration destination" in result.stderr


def test_hcl_rejects_mixed_destination_metadata_for_one_resource_kind(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            _group_record("aws.foo", "new", "store-1/group-new"),
            {
                **_group_record("aws.other", "other", "store-1/group-other"),
                "lookup": {
                    "canonical_id": "store-1/group-other",
                    "import_id": "store-1/group-other",
                    "key": "other",
                    "to": "aws.other.groups[each.key]",
                    "provider": "aws.other",
                },
            },
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )

    assert result.returncode != 0
    assert "homogeneous" in result.stderr


def test_hcl_assessment_rejects_duplicate_manifest_addresses(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    record = _group_record("aws.foo", "new", "store-1/group-new")
    manifest = write_manifest(tmp_path / "imports.jsonl", [record, record])

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )

    assert result.returncode != 0
    assert "duplicate manifest address" in result.stderr


def test_hcl_retains_generated_file_after_plan_failure(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(
        tmp_path, plan_fails=True
    )
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )
    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )
    assert result.returncode != 0
    assert (root / "imports.generated.tf").is_file()


def test_hcl_live_persists_recovery_record_on_failure(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(
        tmp_path, plan_fails=True
    )
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode != 0
    recovery_path = root / ".terraform-import-adoption" / "run-1.recovery.json"
    assert recovery_path.is_file()
    recovery = json.loads(recovery_path.read_text(encoding="utf-8"))
    assert recovery["status"] == "failed"
    assert recovery["run_id"] == "run-1"


def test_hcl_live_reports_recovery_persistence_failure(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(
        tmp_path, plan_fails=True
    )
    recovery_path = root / ".terraform-import-adoption" / "run-1.recovery.json"
    recovery_path.mkdir(parents=True)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode != 0
    assert "unable to persist live recovery record" in result.stderr


def test_hcl_live_rejects_malformed_existing_recovery_record(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(
        tmp_path, plan_fails=True
    )
    recovery_path = root / ".terraform-import-adoption" / "run-1.recovery.json"
    recovery_path.parent.mkdir(parents=True)
    recovery_path.write_text("{}\n", encoding="utf-8")
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode != 0
    assert "unable to persist live recovery record" in result.stderr


def test_hcl_live_applies_exact_saved_plan_after_authorization_and_records_completion(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, calls_file = make_hcl_consumer(tmp_path)
    runner_adapter.write_text(
        runner_adapter.read_text(encoding="utf-8")
        + "runner_apply_saved() {\n"
        + '  if [[ ! -f "$1/.terraform-import-adoption/run-1.authorization.json" ]]; then return 42; fi\n'
        + f"  printf 'apply-saved %s\\n' \"$4\" >> {calls_file!s}\n"
        + '  touch "$1/applied"\n'
        + "}\n",
        encoding="utf-8",
    )
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode == 0
    assert not (root / "imports.generated.tf").exists()
    assert any(
        line.startswith("apply-saved ")
        for line in calls_file.read_text(encoding="utf-8").splitlines()
    )
    records_dir = root / ".terraform-import-adoption"
    authorization = json.loads(
        (records_dir / "run-1.authorization.json").read_text(encoding="utf-8")
    )
    evidence = json.loads(
        (records_dir / "run-1.evidence.json").read_text(encoding="utf-8")
    )
    receipt = json.loads(
        (records_dir / "run-1.receipt.json").read_text(encoding="utf-8")
    )
    assert authorization["run_id"] == "run-1"
    assert evidence["run_id"] == "run-1"
    assert receipt["final_status"] == "completed"
    assert receipt["authorization_digest"].startswith("sha256:")
    assert receipt["evidence_digest"].startswith("sha256:")
    assert evidence["inventory_digests"]["desired"].startswith("sha256:")
    assert evidence["inventory_digests"]["live"].startswith("sha256:")
    assert evidence["inventory_digests"]["state"].startswith("sha256:")
    assert evidence["state_boundary"]["lineage"] == "lineage-1"
    assert evidence["tool_versions"] == {"terraform": "1.9.0"}
    assert evidence["reconciliation"]


def test_hcl_live_rejects_partial_saved_plan_records_without_overwrite(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    adoption_dir = root / ".terraform-import-adoption"
    adoption_dir.mkdir()
    artifact = adoption_dir / "run-1.plan"
    artifact.write_bytes(b"original-plan")
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode != 0
    assert "incomplete" in result.stderr
    assert artifact.read_bytes() == b"original-plan"


@pytest.fixture(scope="module")
def completed_live_run(
    tmp_path_factory: pytest.TempPathFactory,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> dict[str, object]:
    tmp_path = tmp_path_factory.mktemp("immutable-records")
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [_group_record("aws.foo", "new", "store-1/group-new")],
    )
    run_kwargs: dict[str, object] = {
        "root": root,
        "runner_adapter": runner_adapter,
        "resource_adapter": resource_adapter,
        "decision": "execute",
        "extra": ("--live",),
    }

    first_result = run_hcl(manifest, **run_kwargs)
    assert first_result.returncode == 0
    (root / "applied").unlink()

    snapshot = {item: item.read_bytes() for item in root.rglob("*") if item.is_file()}
    return {
        "root": root,
        "manifest": manifest,
        "run_kwargs": run_kwargs,
        "snapshot": snapshot,
    }


@pytest.fixture
def restored_live_run(
    completed_live_run: dict[str, object],
) -> Iterator[dict[str, object]]:
    # consumer_root is absolute in the handoff, so the tree is reset in place instead of copied.
    root: Path = completed_live_run["root"]  # type: ignore[assignment]
    snapshot: dict[Path, bytes] = completed_live_run["snapshot"]  # type: ignore[assignment]
    for item in root.rglob("*"):
        if item.is_file() and item not in snapshot:
            item.unlink()
    for item, content in snapshot.items():
        item.write_bytes(content)
    yield completed_live_run


@pytest.mark.parametrize(
    "record_name",
    ["authorization", "evidence", "recovery", "receipt", "plan-envelope"],
)
def test_hcl_live_rejects_mutated_immutable_record(
    restored_live_run: dict[str, object], run_hcl: RunHcl, record_name: str
) -> None:
    root: Path = restored_live_run["root"]  # type: ignore[assignment]
    manifest: Path = restored_live_run["manifest"]  # type: ignore[assignment]
    run_kwargs: dict[str, object] = restored_live_run["run_kwargs"]  # type: ignore[assignment]

    record_path = root / ".terraform-import-adoption" / f"run-1.{record_name}.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["tampered"] = True
    record_path.write_text(json.dumps(record) + "\n", encoding="utf-8")

    second_result = run_hcl(manifest, **run_kwargs)

    assert second_result.returncode != 0
    assert "immutable" in second_result.stderr or "changed" in second_result.stderr


def test_hcl_live_ignores_records_outside_selected_scope_before_normalization(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            _group_record("aws.foo", "new", "store-1/group-new"),
            {
                "scope": "other",
                "address": "aws.other",
                "resource_kind": "identitystore_group",
                "lookup": {},
                "disposition": "import_candidate",
            },
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode == 0
    assert "aws.other" not in result.stdout + result.stderr


def test_hcl_live_rejects_extra_saved_plan_operations(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    applied_marker = root / "extra-applied"
    runner_adapter.write_text(
        runner_adapter.read_text(encoding="utf-8")
        + "runner_plan_saved() {\n"
        + "  printf '%s' 'saved-plan' > \"$4\"\n"
        + '  printf \'%s\\n\' \'{"actions":[{"address":"aws_identitystore_group.groups[\\"new\\"]","action":"import"},{"address":"aws.extra","action":"import"}]}\'\n'
        + "}\n"
        + f"runner_apply_saved() {{ touch {applied_marker!s}; }}\n",
        encoding="utf-8",
    )
    manifest = write_manifest(
        tmp_path / "imports.jsonl",
        [
            _group_record(
                'aws_identitystore_group.groups["new"]', "new", "store-1/group-new"
            )
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
    )

    assert result.returncode != 0
    assert "extra" in result.stderr
    assert not applied_marker.exists()


def test_hcl_live_applies_only_a_proven_state_move(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    applied_marker = root / "applied"
    runner_adapter.write_text(
        runner_adapter.read_text(encoding="utf-8")
        + "runner_state_identity() {\n"
        + "  if [[ \"$2\" == resource.old ]]; then printf '%s\\n' 'store-1/group-moved'; return 0; fi\n"
        + f"  if [[ \"$2\" == resource.new && -f {applied_marker!s} ]]; then printf '%s\\n' 'store-1/group-moved'; return 0; fi\n"
        + "  return 3\n"
        + "}\n"
        + "runner_plan_json() {\n"
        + f'  if [[ -f {applied_marker!s} ]]; then printf \'%s\\n\' \'{{"actions":[]}}\'; else printf \'%s\\n\' \'{{"actions":[{{"address":"resource.new","action":"moved","from":"resource.old","to":"resource.new"}}]}}\'; fi\n'
        + "}\n"
        + 'runner_plan_saved() { printf \'%s\' \'moved-plan\' > "$4"; printf \'%s\\n\' \'{"actions":[{"address":"resource.new","action":"moved","from":"resource.old","to":"resource.new"}]}\'; }\n'
        + f"runner_apply_saved() {{ touch {applied_marker!s}; }}\n",
        encoding="utf-8",
    )
    manifest = write_manifest(
        tmp_path / "moves.jsonl",
        [
            {
                "scope": "interop",
                "address": "resource.new",
                "resource_kind": "generic_group",
                "lookup": {
                    "canonical_id": "store-1/group-moved",
                    "import_id": "store-1/group-moved",
                    "key": "new",
                    "to": "resource.groups[each.key]",
                    "provider": "aws.identity_center",
                },
                "disposition": "moved_candidate",
                "move": {
                    "from": "resource.old",
                    "to": "resource.new",
                    "canonical_id": "store-1/group-moved",
                    "state_lineage": "lineage-1",
                    "collision_free": True,
                    "remote_mutation": False,
                },
            }
        ],
    )

    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
        decision="execute",
        extra=("--live",),
        handoff_overrides={"state_move": True},
    )

    assert result.returncode == 0
    assert '"status":"moved"' in result.stdout
    assert not (root / "imports.generated.tf").exists()


@pytest.mark.parametrize("bad_field", ["to", "provider"])
def test_hcl_requires_adapter_owned_destination_metadata(
    tmp_path: Path,
    make_hcl_consumer: MakeHclConsumer,
    run_hcl: RunHcl,
    write_manifest: WriteManifest,
    bad_field: str,
) -> None:
    root, runner_adapter, resource_adapter, _ = make_hcl_consumer(tmp_path)
    record = _group_record("aws.foo", "new", "id")
    record["lookup"][bad_field] = ""
    manifest = write_manifest(tmp_path / "imports.jsonl", [record])
    result = run_hcl(
        manifest,
        root=root,
        runner_adapter=runner_adapter,
        resource_adapter=resource_adapter,
    )
    assert result.returncode != 0
    assert "metadata" in result.stderr
