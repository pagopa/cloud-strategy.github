import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

import yaml

REPO_ROOT = next(
    parent
    for parent in Path(__file__).resolve().parents
    if (parent / "AGENTS.md").exists() and (parent / ".github").exists()
)
COPILOT_PATH = REPO_ROOT / ".github/agents/internal-luna-executor.agent.md"
CODEX_PATH = REPO_ROOT / ".codex/agents/internal-luna-executor.toml"
SECTION_HEADINGS = ["Role", "Boundaries", "Output Expectations"]
EXPECTED_TOOLS = {"read", "search", "web", "edit", "execute"}
EXPECTED_PROTOCOL = "internal-subagent-contract/v1"
CONTRACT_SCRIPT = (
    REPO_ROOT / ".github/skills/internal-subagent-contract/scripts/subagent_contract.py"
)
ADAPTER_OWNED_FIELDS = {"brief_sha256", "progress_signature", "budgets_used"}


def _parse_copilot(path: Path) -> tuple[dict, str]:
    content = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    assert match is not None
    return yaml.safe_load(match.group(1)), content[match.end() :]


def _headings(body: str) -> list[str]:
    return re.findall(r"^#{1,6}\s+(.+?)\s*$", body, re.MULTILINE)


def test_internal_luna_executor_copilot_profile() -> None:
    frontmatter, body = _parse_copilot(COPILOT_PATH)

    assert frontmatter["name"] == "internal-luna-executor"
    assert frontmatter["model"] == "GPT-6 Luna"
    assert "effort" not in frontmatter
    assert frontmatter["user-invocable"] is False
    assert frontmatter["disable-model-invocation"] is False
    assert frontmatter["agents"] == []
    assert set(frontmatter["tools"]) == EXPECTED_TOOLS
    assert _headings(body) == ["Luna Executor", *SECTION_HEADINGS]
    assert EXPECTED_PROTOCOL in body


def test_internal_luna_executor_codex_profile() -> None:
    payload = tomllib.loads(CODEX_PATH.read_text(encoding="utf-8"))
    instructions = payload["developer_instructions"]

    assert payload["name"] == "internal-luna-executor"
    assert payload["model"] == "gpt-6-luna"
    assert payload["model_reasoning_effort"] == "high"
    assert payload["sandbox_mode"] == "workspace-write"
    assert _headings(instructions) == SECTION_HEADINGS
    assert EXPECTED_PROTOCOL in instructions


def test_both_profiles_ship_the_same_worker_instructions() -> None:
    _, body = _parse_copilot(COPILOT_PATH)
    payload = tomllib.loads(CODEX_PATH.read_text(encoding="utf-8"))

    shared = body.split("# Luna Executor", 1)[1].strip()
    assert shared == payload["developer_instructions"].strip()


def test_payload_example_matches_the_contract_fields() -> None:
    spec = importlib.util.spec_from_file_location("subagent_contract", CONTRACT_SCRIPT)
    assert spec is not None and spec.loader is not None
    contract = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = contract
    spec.loader.exec_module(contract)

    _, body = _parse_copilot(COPILOT_PATH)
    example = re.search(r"```json\n(.*?)```", body, re.DOTALL)
    assert example is not None
    payload = json.loads(example.group(1))

    assert set(payload) == contract.RESULT_FIELDS - ADAPTER_OWNED_FIELDS
    assert set(payload["retry"]) == {"recommended", "reason", "required_new_input"}


def test_model_version_lives_only_in_the_model_field() -> None:
    frontmatter, body = _parse_copilot(COPILOT_PATH)
    payload = tomllib.loads(CODEX_PATH.read_text(encoding="utf-8"))

    assert frontmatter["model"].lower().replace(" ", "-") == payload["model"]
    assert frontmatter["description"] == payload["description"]
    for text in (
        frontmatter["description"],
        body,
        payload["developer_instructions"],
    ):
        assert not re.search(r"gpt-?\s?\d", text, re.IGNORECASE)
