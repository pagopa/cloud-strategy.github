import json
import re
import tomllib
from pathlib import Path

import yaml

REPO_ROOT = next(
    parent
    for parent in Path(__file__).resolve().parents
    if (parent / "AGENTS.md").exists() and (parent / ".github").exists()
)
CODEX_PATH = REPO_ROOT / ".codex/agents/internal-gateway-critical-master.toml"
COPILOT_PATH = REPO_ROOT / ".github/agents/internal-gateway-critical-master.agent.md"
OPENCODE_PATH = REPO_ROOT / ".opencode/agents/internal-gateway-critical-master.md"
CORE_SKILL_ENTRY = "- `internal-gateway-critical-master`"
SKILL_PATH = REPO_ROOT / ".github/skills/internal-gateway-critical-master/SKILL.md"
CALLER_ADAPTER_PATH = (
    REPO_ROOT
    / ".github/skills/internal-gateway-critical-master/references/caller-adapter.md"
)
BLOCKER_DIAGRAM_PATH = (
    REPO_ROOT
    / ".github/skills/internal-gateway-critical-master/references/blocker-diagram.md"
)
REPORT_FORMATS_PATH = (
    REPO_ROOT
    / ".github/skills/internal-gateway-critical-master/references/report-formats.md"
)
EVAL_PACK_PATH = (
    REPO_ROOT
    / ".github/skills/internal-gateway-critical-master/tests/evaluation/evals.json"
)


def _parse_frontmatter(path: Path) -> tuple[dict, str]:
    content = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    assert match is not None
    return yaml.safe_load(match.group(1)), content[match.end() :]


def test_internal_gateway_critical_master_codex_declares_required_core_skill() -> None:
    payload = tomllib.loads(CODEX_PATH.read_text(encoding="utf-8"))

    assert payload["skills"]["config"] == [
        {
            "path": "~/.agents/skills/internal-gateway-critical-master/SKILL.md",
            "enabled": True,
        }
    ]


def test_internal_gateway_critical_master_copilot_contract() -> None:
    frontmatter, body = _parse_frontmatter(COPILOT_PATH)

    assert set(frontmatter) == {"name", "description", "tools", "agents"}
    assert frontmatter["name"] == "internal-gateway-critical-master"
    assert frontmatter["description"].startswith("Use this agent when")
    assert frontmatter["tools"] == ["read", "search"]
    assert frontmatter["agents"] == []

    headings = re.findall(r"^##\s+(.+?)\s*$", body, re.MULTILINE)
    assert headings == [
        "Role",
        "Core Skill",
        "Context and Input",
        "Operating Boundary",
        "Output",
        "No-context Failure",
    ]
    assert body.count(CORE_SKILL_ENTRY) == 1


def test_internal_gateway_critical_master_codex_contract() -> None:
    payload = tomllib.loads(CODEX_PATH.read_text(encoding="utf-8"))
    instructions = payload["developer_instructions"]

    assert CODEX_PATH.stem == payload["name"] == "internal-gateway-critical-master"
    assert payload["description"]
    assert "model" not in payload
    assert "model_reasoning_effort" not in payload
    assert payload["sandbox_mode"] == "read-only"
    assert isinstance(instructions, str)
    assert instructions.strip()


def test_internal_gateway_critical_master_opencode_native_contract() -> None:
    frontmatter, body = _parse_frontmatter(OPENCODE_PATH)

    assert frontmatter["description"].startswith("Use this agent when")
    assert frontmatter["mode"] == "subagent"
    assert frontmatter["hidden"] is True
    assert "model" not in frontmatter
    assert frontmatter["permission"] == {
        "read": "allow",
        "grep": "allow",
        "glob": "allow",
        "edit": "deny",
        "bash": "deny",
        "list": "allow",
    }
    assert body.count(CORE_SKILL_ENTRY) == 1


def test_internal_gateway_critical_master_redesign_contract() -> None:
    skill = SKILL_PATH.read_text(encoding="utf-8")
    body = skill.split("---", 2)[-1]

    assert len([line for line in body.splitlines() if line.strip()]) <= 220
    assert not REPORT_FORMATS_PATH.exists()
    assert not CALLER_ADAPTER_PATH.exists()
    assert BLOCKER_DIAGRAM_PATH.is_file()

    pack = json.loads(EVAL_PACK_PATH.read_text(encoding="utf-8"))
    case_ids = {case["id"] for case in pack["cases"]}
    required_ids = {
        "C-CODE-DIFF-CHALLENGE",
        "C-DIFF-OPERATIONAL-FOCUS",
        "C-SOLID-ZERO-FINDINGS",
        "C-NEGOTIATION-OR-PERSONAL",
        "C-REGULATED-DOMAIN",
    }
    assert required_ids <= case_ids
    assert not case_ids & {
        "C-CALLER-IDEA-ADAPTER",
        "C-CONTRIBUTOR-MODE",
        "C-COMPETING-OWNER",
    }

    serialized = json.dumps(pack)
    assert "references/report-formats.md" not in serialized
    assert "references/caller-adapter.md" not in serialized
