#!/usr/bin/env python3
"""Summarize Copilot prompt export JSON files without exposing raw bodies."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SKILL_BLOCK_RE = re.compile(r"<skill>\s*(.*?)</skill>", re.DOTALL)
SKILL_NAME_TAG_RE = re.compile(r"<name>\s*([^<]+?)\s*</name>")
SKILL_PATH_TAG_RE = re.compile(r"<path>\s*([^<]+?)\s*</path>")
SKILL_FRONTMATTER_NAME_RE = re.compile(r"^name:\s*(.+)$", re.MULTILINE)
SKILL_FRONTMATTER_DESCRIPTION_RE = re.compile(r"^description:\s*(.+)$", re.MULTILINE)
SKILL_INVENTORY_RE = re.compile(
    r"^- `?([^`:]+(?::[^`]+)?)`?:\s*(.*?)\s+\(file:\s*([^)]+)\)",
    re.MULTILINE,
)
PATH_IN_TEXT_RE = re.compile(
    r"(?:(?:file|path|uri|resourcePath|filePath|fileUri)[\"']?\s*[:=]\s*[\"'])([^\"']+)"
)
PATH_KEYS = frozenset(
    {
        "file",
        "filePath",
        "file_path",
        "fileUri",
        "file_uri",
        "path",
        "resourcePath",
        "resource_path",
        "uri",
    }
)
SYSTEM_ROLES = frozenset({"0", "system", "developer"})
SEQUENCE_DIAGNOSTIC_LIMIT = 10
CACHE_DROP_EVENT_THRESHOLD_TOKENS = 8_000
PAYLOAD_TO_NONCACHE_TOOL_BYTES_THRESHOLD = 10_000
NANO_AIU_PER_AIU = 1_000_000_000

VOLATILE_KEYS = frozenset(
    {
        "exported_at",
        "exportedAt",
        "generated_at",
        "generatedAt",
        "created_at",
        "createdAt",
        "file_path",
    }
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize Copilot prompt export JSON files."
    )
    parser.add_argument(
        "inputs", nargs="+", help="One or more Copilot prompt export JSON files."
    )
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    return parser.parse_args(argv)


def strip_volatile(value: object) -> object:
    if isinstance(value, dict):
        return {
            key: strip_volatile(item)
            for key, item in sorted(value.items())
            if key not in VOLATILE_KEYS
        }
    if isinstance(value, list):
        return [strip_volatile(item) for item in value]
    return value


def stable_identity(value: object) -> str:
    normalized = strip_volatile(value)
    payload = json.dumps(normalized, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def as_int(value: object) -> int:
    return int(value) if isinstance(value, (int, float)) else 0


def as_float(value: object) -> float:
    return float(value) if isinstance(value, (int, float)) else 0.0


def read_dict(value: object) -> dict[str, object]:
    return value if isinstance(value, dict) else {}


def read_list(value: object) -> list[object]:
    return value if isinstance(value, list) else []


def first_int(mapping: dict[str, object], *keys: str) -> int | None:
    for key in keys:
        value = mapping.get(key)
        if isinstance(value, (int, float)):
            return int(value)
    return None


def first_float(mapping: dict[str, object], *keys: str) -> float | None:
    for key in keys:
        value = mapping.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    return None


def first_str(mapping: dict[str, object], *keys: str) -> str:
    for key in keys:
        value = mapping.get(key)
        if isinstance(value, str) and value:
            return value
    return ""


def short_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]


def tool_name_from_log(log: dict[str, object]) -> str:
    tool_value = log.get("tool")
    if isinstance(tool_value, str) and tool_value:
        return tool_value
    if isinstance(tool_value, dict):
        tool_name = first_str(tool_value, "tool_name", "toolName", "name", "id", "tool")
        if tool_name:
            return tool_name
    return first_str(log, "tool_name", "toolName", "name")


def measure_payload_bytes(value: object) -> int:
    if value is None:
        return 0
    if isinstance(value, bytes):
        return len(value)
    if isinstance(value, str):
        return len(value.encode("utf-8"))
    if isinstance(
        value, (int, float, bool)
    ):  # pragma: no cover - simple primitive fast path
        return len(str(value).encode("utf-8"))
    normalized = strip_volatile(value)
    payload = json.dumps(normalized, sort_keys=True, separators=(",", ":"))
    return len(payload.encode("utf-8"))


def normalized_kind(value: object) -> str:
    return str(value or "").replace("_", "").replace("-", "").lower()


def read_request_messages(log: dict[str, object]) -> list[dict[str, object]]:
    metadata = read_dict(log.get("metadata"))
    request_messages = (
        log.get("requestMessages")
        or log.get("request_messages")
        or metadata.get("requestMessages")
        or metadata.get("request_messages")
    )
    if isinstance(request_messages, dict):
        return [
            item
            for item in read_list(request_messages.get("messages"))
            if isinstance(item, dict)
        ]
    if isinstance(request_messages, list):
        return [item for item in request_messages if isinstance(item, dict)]
    return []


def message_text(message: dict[str, object]) -> str:
    content = message.get("content")
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""

    parts: list[str] = []
    for item in content:
        if isinstance(item, str):
            parts.append(item)
            continue
        if isinstance(item, dict) and isinstance(item.get("text"), str):
            parts.append(str(item["text"]))
    return "\n".join(parts)


def is_system_message(message: dict[str, object]) -> bool:
    return str(message.get("role", "")).lower() in SYSTEM_ROLES


def extract_skill_metadata(text: str) -> list[dict[str, object]]:
    blocks: list[dict[str, object]] = []
    for match in SKILL_BLOCK_RE.finditer(text):
        block = match.group(1)
        name_match = SKILL_NAME_TAG_RE.search(
            block
        ) or SKILL_FRONTMATTER_NAME_RE.search(block)
        description_match = SKILL_FRONTMATTER_DESCRIPTION_RE.search(block)
        path_match = SKILL_PATH_TAG_RE.search(block)
        skill_id = name_match.group(1).strip() if name_match else ""
        path = path_match.group(1).strip() if path_match else ""
        description = description_match.group(1).strip() if description_match else ""
        blocks.append(
            {
                "skill_id": skill_id,
                "path": path,
                "block_bytes": len(match.group(0).encode("utf-8")),
                "description_bytes": len(description.encode("utf-8")),
            }
        )

    for skill_id, description, path in SKILL_INVENTORY_RE.findall(text):
        blocks.append(
            {
                "skill_id": skill_id.strip(),
                "path": path.strip(),
                "block_bytes": len(description.encode("utf-8")),
                "description_bytes": len(description.strip().encode("utf-8")),
            }
        )
    return blocks


def looks_like_path(value: str) -> bool:
    if not value or len(value) > 500:
        return False
    return (
        value.startswith(("/", "./", "../", "file://"))
        or ".github/" in value
        or "tmp/" in value
        or "/" in value
    )


def collect_path_values(value: object) -> list[str]:
    paths: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key in PATH_KEYS and isinstance(item, str) and looks_like_path(item):
                paths.append(item)
            paths.extend(collect_path_values(item))
        return paths
    if isinstance(value, list):
        for item in value:
            paths.extend(collect_path_values(item))
        return paths
    if isinstance(value, str):
        for match in PATH_IN_TEXT_RE.findall(value):
            if looks_like_path(match):
                paths.append(match)
    return paths


def summarize_prompt_composition(logs: list[dict[str, object]]) -> dict[str, object]:
    system_hash_counts: Counter[str] = Counter()
    system_hash_bytes: dict[str, int] = {}
    skill_metadata_blocks: list[dict[str, object]] = []
    skill_descriptions_by_key: dict[tuple[str, str], dict[str, object]] = {}
    attachment_counts: Counter[str] = Counter()
    gateway_message_count = 0
    superpowers_message_count = 0
    gateway_superpowers_co_present_count = 0

    for log in logs:
        for message in read_request_messages(log):
            text = message_text(message)
            if is_system_message(message):
                message_bytes = len(text.encode("utf-8"))
                digest = short_hash(text)
                system_hash_counts[digest] += 1
                system_hash_bytes[digest] = message_bytes

            if text:
                has_gateway = "internal-gateway-" in text
                has_superpowers = "superpowers-" in text
                gateway_message_count += 1 if has_gateway else 0
                superpowers_message_count += 1 if has_superpowers else 0
                gateway_superpowers_co_present_count += (
                    1 if has_gateway and has_superpowers else 0
                )

                for block in extract_skill_metadata(text):
                    skill_metadata_blocks.append(block)
                    key = (
                        str(block.get("skill_id") or ""),
                        str(block.get("path") or ""),
                    )
                    current = skill_descriptions_by_key.get(key)
                    if current is None or as_int(
                        block.get("description_bytes")
                    ) > as_int(current.get("description_bytes")):
                        skill_descriptions_by_key[key] = {
                            "skill_id": key[0],
                            "path": key[1],
                            "description_bytes": as_int(block.get("description_bytes")),
                        }

            attachment_counts.update(collect_path_values(message))

    repeated_hashes = [
        {
            "hash": digest,
            "occurrences": count,
            "bytes": system_hash_bytes.get(digest, 0),
        }
        for digest, count in sorted(
            system_hash_counts.items(), key=lambda item: (-item[1], item[0])
        )
        if count > 1
    ]
    largest_skill_descriptions = sorted(
        skill_descriptions_by_key.values(),
        key=lambda item: (
            -as_int(item.get("description_bytes")),
            str(item.get("skill_id")),
            str(item.get("path")),
        ),
    )[:10]
    duplicate_attachment_paths = [
        {"path": path, "occurrences": count}
        for path, count in sorted(
            attachment_counts.items(), key=lambda item: (-item[1], item[0])
        )
        if count > 1
    ][:25]

    return {
        "system_message_count": sum(system_hash_counts.values()),
        "system_message_total_bytes": sum(
            system_hash_bytes[digest] * count
            for digest, count in system_hash_counts.items()
        ),
        "repeated_system_message_hashes": repeated_hashes,
        "skill_metadata_block_count": len(skill_metadata_blocks),
        "skill_metadata_total_bytes": sum(
            as_int(block.get("block_bytes")) for block in skill_metadata_blocks
        ),
        "largest_skill_descriptions": largest_skill_descriptions,
        "gateway_message_count": gateway_message_count,
        "superpowers_message_count": superpowers_message_count,
        "gateway_superpowers_co_present_count": gateway_superpowers_co_present_count,
        "duplicate_attachment_paths": duplicate_attachment_paths,
    }


def summarize_prompt_log(log: dict[str, object]) -> dict[str, object]:
    metadata = read_dict(log.get("metadata"))
    usage = read_dict(
        metadata.get("usage") or log.get("usage") or log.get("tokenUsage")
    )
    copilot_usage = read_dict(usage.get("copilot_usage") or usage.get("copilotUsage"))

    usage_nano_aiu = first_float(copilot_usage, "total_nano_aiu", "totalNanoAiu")
    usage_aiu_total = (
        None if usage_nano_aiu is None else usage_nano_aiu / NANO_AIU_PER_AIU
    )
    metadata_aiu_total = first_float(metadata, "copilotUsageAic", "copilot_usage_aic")

    prompt_tokens = first_int(
        usage, "prompt_tokens", "promptTokens", "input_tokens", "inputTokens"
    )
    if prompt_tokens is None:
        prompt_tokens = first_int(metadata, "maxPromptTokens", "max_prompt_tokens") or 0

    prompt_token_details = read_dict(
        usage.get("prompt_tokens_details") or usage.get("promptTokensDetails")
    )
    cached_tokens = first_int(prompt_token_details, "cached_tokens", "cachedTokens")
    if cached_tokens is None:
        cached_tokens = (
            first_int(
                usage, "cachedPromptTokens", "cached_input_tokens", "cachedTokens"
            )
            or 0
        )

    completion_tokens = (
        first_int(
            usage,
            "completion_tokens",
            "completionTokens",
            "output_tokens",
            "outputTokens",
        )
        or 0
    )

    reasoning_tokens = first_int(usage, "reasoning_tokens", "reasoningTokens")
    if reasoning_tokens is None:
        completion_details = read_dict(
            usage.get("completion_tokens_details")
            or usage.get("completionTokensDetails")
        )
        reasoning_tokens = (
            first_int(completion_details, "reasoning_tokens", "reasoningTokens") or 0
        )

    tool_name = tool_name_from_log(log)
    kind = normalized_kind(log.get("kind") or log.get("type"))
    tool_kind = normalized_kind(tool_name)
    is_tool = "tool" in kind or "tool" in tool_kind
    payload_bytes = 0
    if is_tool:
        payload_bytes = measure_payload_bytes(
            log.get("args") or log.get("arguments") or log.get("input")
        )
        payload_bytes += measure_payload_bytes(
            log.get("response") or log.get("result") or log.get("output")
        )

    return {
        "log_id": first_str(log, "id", "spanId", "span_id", "name"),
        "model": first_str(metadata, "model"),
        "prompt_tokens": prompt_tokens,
        "cached_tokens": cached_tokens,
        "non_cached_input_tokens": max(prompt_tokens - cached_tokens, 0),
        "completion_tokens": completion_tokens,
        "reasoning_tokens": reasoning_tokens,
        "tool_name": tool_name,
        "tool_call": is_tool,
        "tool_payload_bytes": payload_bytes,
        "retry_hint": "retry" in tool_kind or "retry" in kind,
        "aiu_total": usage_aiu_total
        if usage_aiu_total is not None
        else metadata_aiu_total,
        "usage_signature": stable_identity(
            {
                "prompt_tokens": prompt_tokens,
                "cached_tokens": cached_tokens,
                "completion_tokens": completion_tokens,
                "reasoning_tokens": reasoning_tokens,
                "tool_payload_bytes": payload_bytes,
                "aiu_total": usage_aiu_total
                if usage_aiu_total is not None
                else metadata_aiu_total,
            }
        ),
    }


def is_token_request_summary(summary: dict[str, object]) -> bool:
    return not bool(summary.get("tool_call")) and any(
        as_int(summary.get(key))
        for key in (
            "prompt_tokens",
            "cached_tokens",
            "completion_tokens",
            "reasoning_tokens",
        )
    )


def sequence_diagnostic_record(
    *,
    prompt_id: str,
    current: dict[str, object],
    previous: dict[str, object],
    previous_tool_payload_bytes: int,
    previous_tool_names: list[str],
) -> dict[str, object]:
    cached_tokens = as_int(current.get("cached_tokens"))
    previous_cached_tokens = as_int(previous.get("cached_tokens"))
    prompt_tokens = as_int(current.get("prompt_tokens"))
    previous_prompt_tokens = as_int(previous.get("prompt_tokens"))
    return {
        "prompt_id": prompt_id,
        "request_id": str(current.get("log_id") or ""),
        "model": str(current.get("model") or ""),
        "prompt_tokens": prompt_tokens,
        "cached_tokens": cached_tokens,
        "non_cached_input_tokens": as_int(current.get("non_cached_input_tokens")),
        "previous_cached_tokens": previous_cached_tokens,
        "cache_delta_tokens": cached_tokens - previous_cached_tokens,
        "prompt_delta_tokens": prompt_tokens - previous_prompt_tokens,
        "previous_tool_payload_bytes": previous_tool_payload_bytes,
        "previous_tool_names": previous_tool_names,
    }


def top_sequence_records(
    records: list[dict[str, object]], key: str, *, reverse: bool = True
) -> list[dict[str, object]]:
    return sorted(
        records,
        key=lambda item: (
            as_int(item.get(key)),
            as_int(item.get("previous_tool_payload_bytes")),
            str(item.get("request_id") or ""),
        ),
        reverse=reverse,
    )[:SEQUENCE_DIAGNOSTIC_LIMIT]


def summarize_sequence_diagnostics(
    log_summaries: list[dict[str, object]], *, prompt_id: str
) -> dict[str, object]:
    records: list[dict[str, object]] = []
    previous_request: dict[str, object] | None = None
    previous_tool_payload_bytes = 0
    previous_tool_names: list[str] = []

    for summary in log_summaries:
        if summary.get("tool_call"):
            previous_tool_payload_bytes += as_int(summary.get("tool_payload_bytes"))
            tool_name = str(summary.get("tool_name") or "")
            if tool_name:
                previous_tool_names.append(tool_name)
            continue

        if not is_token_request_summary(summary):
            continue

        if previous_request is not None:
            records.append(
                sequence_diagnostic_record(
                    prompt_id=prompt_id,
                    current=summary,
                    previous=previous_request,
                    previous_tool_payload_bytes=previous_tool_payload_bytes,
                    previous_tool_names=previous_tool_names,
                )
            )

        previous_request = summary
        previous_tool_payload_bytes = 0
        previous_tool_names = []

    return {
        "top_non_cached_spikes": top_sequence_records(
            records, "non_cached_input_tokens"
        ),
        "cache_drop_events": top_sequence_records(
            [
                record
                for record in records
                if as_int(record.get("cache_delta_tokens"))
                <= -CACHE_DROP_EVENT_THRESHOLD_TOKENS
            ],
            "cache_delta_tokens",
            reverse=False,
        ),
        "payload_to_noncache_candidates": top_sequence_records(
            [
                record
                for record in records
                if as_int(record.get("previous_tool_payload_bytes"))
                >= PAYLOAD_TO_NONCACHE_TOOL_BYTES_THRESHOLD
            ],
            "previous_tool_payload_bytes",
        ),
    }


def summarize_prompt_export(
    prompt_export: dict[str, object], *, source_name: str
) -> list[dict[str, object]]:
    summaries: list[dict[str, object]] = []
    prompts = read_list(prompt_export.get("prompts"))

    for index, prompt in enumerate(prompts, start=1):
        if not isinstance(prompt, dict):
            continue

        logs = [
            item for item in read_list(prompt.get("logs")) if isinstance(item, dict)
        ]
        log_summaries = [summarize_prompt_log(log) for log in logs]
        prompt_series = [
            as_int(summary["prompt_tokens"])
            for summary in log_summaries
            if summary["prompt_tokens"]
            or summary["cached_tokens"]
            or summary["completion_tokens"]
            or summary["reasoning_tokens"]
            or summary["tool_payload_bytes"]
        ]

        tool_counts_by_name: dict[str, int] = defaultdict(int)
        tool_payload_bytes_by_name: dict[str, int] = defaultdict(int)
        retry_groups: dict[str, dict[str, object]] = {}

        prompt_tokens_total = 0
        cache_read_tokens = 0
        non_cached_input_tokens = 0
        completion_tokens_total = 0
        reasoning_tokens_total = 0
        aiu_total = 0.0
        tool_payload_bytes_total = 0
        tool_calls = 0

        for summary in log_summaries:
            prompt_tokens_total += as_int(summary["prompt_tokens"])
            cache_read_tokens += as_int(summary["cached_tokens"])
            non_cached_input_tokens += as_int(summary["non_cached_input_tokens"])
            completion_tokens_total += as_int(summary["completion_tokens"])
            reasoning_tokens_total += as_int(summary["reasoning_tokens"])
            if summary.get("aiu_total") is not None:
                aiu_total += as_float(summary.get("aiu_total"))
            tool_payload_bytes_total += as_int(summary["tool_payload_bytes"])

            tool_name = str(summary["tool_name"])
            if summary["tool_call"] and tool_name:
                tool_calls += 1
                tool_counts_by_name[tool_name] += 1
                tool_payload_bytes_by_name[tool_name] += as_int(
                    summary["tool_payload_bytes"]
                )

            signature = str(summary["usage_signature"])
            retry_group = retry_groups.setdefault(
                signature,
                {
                    "prompt_name": first_str(
                        prompt, "promptId", "prompt_id", "id", "title"
                    )
                    or f"prompt-{index}",
                    "log_name": tool_name,
                    "occurrences": 0,
                    "prompt_tokens": as_int(summary["prompt_tokens"]),
                    "cached_tokens": as_int(summary["cached_tokens"]),
                    "completion_tokens": as_int(summary["completion_tokens"]),
                    "reasoning_tokens": as_int(summary["reasoning_tokens"]),
                    "retry_hint": False,
                },
            )
            retry_group["occurrences"] = as_int(retry_group["occurrences"]) + 1
            retry_group["retry_hint"] = bool(retry_group["retry_hint"]) or bool(
                summary["retry_hint"]
            )
            if not retry_group["log_name"] and tool_name:
                retry_group["log_name"] = tool_name

        top_tool_payloads = [
            {
                "tool_name": tool_name,
                "payload_bytes": payload_bytes,
                "call_count": tool_counts_by_name[tool_name],
            }
            for tool_name, payload_bytes in sorted(
                tool_payload_bytes_by_name.items(),
                key=lambda item: (-item[1], -tool_counts_by_name[item[0]], item[0]),
            )
        ]

        retry_like_duplicate_records = [
            record
            for record in sorted(
                retry_groups.values(),
                key=lambda item: (
                    -as_int(item["occurrences"]),
                    str(item["prompt_name"]),
                    str(item["log_name"]),
                ),
            )
            if as_int(record["occurrences"]) > 1 and bool(record["retry_hint"])
        ]
        composition = summarize_prompt_composition(logs)
        prompt_id = (
            first_str(prompt, "promptId", "prompt_id", "id", "title")
            or f"prompt-{index}"
        )
        sequence_diagnostics = summarize_sequence_diagnostics(
            log_summaries, prompt_id=prompt_id
        )

        summaries.append(
            {
                "source_name": source_name,
                "prompt_id": prompt_id,
                "title": first_str(prompt, "title", "name") or f"prompt-{index}",
                "request_count": len(logs),
                "prompt_tokens": prompt_tokens_total,
                "cache_read_tokens": cache_read_tokens,
                "non_cached_input_tokens": non_cached_input_tokens,
                "completion_tokens": completion_tokens_total,
                "reasoning_tokens": reasoning_tokens_total,
                "aiu_total": round(aiu_total, 6),
                "max_prompt_tokens": max(prompt_series) if prompt_series else 0,
                "first_context_tokens": prompt_series[0] if prompt_series else 0,
                "last_context_tokens": prompt_series[-1] if prompt_series else 0,
                "context_growth_tokens": max(
                    (prompt_series[-1] - prompt_series[0])
                    if len(prompt_series) > 1
                    else 0,
                    0,
                ),
                "tool_calls": tool_calls,
                "tool_payload_bytes": tool_payload_bytes_total,
                "tool_counts_by_name": dict(sorted(tool_counts_by_name.items())),
                "top_tool_payloads": top_tool_payloads,
                "retry_like_duplicate_records": retry_like_duplicate_records,
                **sequence_diagnostics,
                "composition": composition,
            }
        )

    return summaries


def load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(
            f"{path.name}: invalid JSON at line {error.lineno} column {error.colno}"
        ) from error


def summarize_input(path: Path) -> tuple[str, list[dict[str, object]], int]:
    data = load_json(path)
    if isinstance(data, dict) and isinstance(data.get("prompts"), list):
        return "prompt-export", summarize_prompt_export(data, source_name=path.name), 1
    return "unknown", [], 0


def aggregate_summaries(summaries: list[dict[str, object]]) -> dict[str, object]:
    tool_counts_by_name: dict[str, int] = defaultdict(int)
    tool_payload_bytes_by_name: dict[str, int] = defaultdict(int)
    retry_like_duplicate_records: list[dict[str, object]] = []
    system_hash_counts: Counter[str] = Counter()
    system_hash_bytes: dict[str, int] = {}
    skill_descriptions_by_key: dict[tuple[str, str], dict[str, object]] = {}
    duplicate_attachment_counts: Counter[str] = Counter()
    top_non_cached_spikes: list[dict[str, object]] = []
    cache_drop_events: list[dict[str, object]] = []
    payload_to_noncache_candidates: list[dict[str, object]] = []
    max_prompt_tokens = 0
    first_context_tokens = 0
    last_context_tokens = 0
    context_growth_tokens = 0

    for summary in summaries:
        max_prompt_tokens = max(
            max_prompt_tokens, as_int(summary.get("max_prompt_tokens"))
        )
        if not first_context_tokens and summary.get("first_context_tokens") is not None:
            first_context_tokens = as_int(summary.get("first_context_tokens"))
        if summary.get("last_context_tokens") is not None:
            last_context_tokens = as_int(summary.get("last_context_tokens"))
        context_growth_tokens += as_int(summary.get("context_growth_tokens"))

        for tool_name, count in read_dict(summary.get("tool_counts_by_name")).items():
            tool_counts_by_name[str(tool_name)] += as_int(count)
        for item in read_list(summary.get("top_tool_payloads")):
            if isinstance(item, dict):
                tool_payload_bytes_by_name[str(item.get("tool_name") or "")] += as_int(
                    item.get("payload_bytes")
                )
        for record in read_list(summary.get("retry_like_duplicate_records")):
            if isinstance(record, dict):
                retry_like_duplicate_records.append(record)
        for record in read_list(summary.get("top_non_cached_spikes")):
            if isinstance(record, dict):
                top_non_cached_spikes.append(record)
        for record in read_list(summary.get("cache_drop_events")):
            if isinstance(record, dict):
                cache_drop_events.append(record)
        for record in read_list(summary.get("payload_to_noncache_candidates")):
            if isinstance(record, dict):
                payload_to_noncache_candidates.append(record)
        composition = read_dict(summary.get("composition"))
        for item in read_list(composition.get("repeated_system_message_hashes")):
            if isinstance(item, dict):
                digest = str(item.get("hash") or "")
                system_hash_counts[digest] += as_int(item.get("occurrences"))
                system_hash_bytes[digest] = as_int(item.get("bytes"))
        for item in read_list(composition.get("largest_skill_descriptions")):
            if isinstance(item, dict):
                key = (str(item.get("skill_id") or ""), str(item.get("path") or ""))
                current = skill_descriptions_by_key.get(key)
                if current is None or as_int(item.get("description_bytes")) > as_int(
                    current.get("description_bytes")
                ):
                    skill_descriptions_by_key[key] = {
                        "skill_id": key[0],
                        "path": key[1],
                        "description_bytes": as_int(item.get("description_bytes")),
                    }
        for item in read_list(composition.get("duplicate_attachment_paths")):
            if isinstance(item, dict):
                duplicate_attachment_counts[str(item.get("path") or "")] += as_int(
                    item.get("occurrences")
                )

    top_tool_payloads = [
        {
            "tool_name": tool_name,
            "payload_bytes": payload_bytes,
            "call_count": tool_counts_by_name[tool_name],
        }
        for tool_name, payload_bytes in sorted(
            tool_payload_bytes_by_name.items(),
            key=lambda item: (-item[1], -tool_counts_by_name[item[0]], item[0]),
        )
    ]
    prompt_tokens = sum(as_int(summary.get("prompt_tokens")) for summary in summaries)
    cache_read_tokens = sum(
        as_int(summary.get("cache_read_tokens")) for summary in summaries
    )
    aiu_total = round(
        sum(
            as_float(summary.get("aiu_total"))
            for summary in summaries
            if summary.get("aiu_total") is not None
        ),
        6,
    )
    repeated_system_message_hashes = [
        {
            "hash": digest,
            "occurrences": count,
            "bytes": system_hash_bytes.get(digest, 0),
        }
        for digest, count in sorted(
            system_hash_counts.items(), key=lambda item: (-item[1], item[0])
        )
        if count > 1
    ]

    return {
        "prompt_count": len(summaries),
        "request_count": sum(
            as_int(summary.get("request_count")) for summary in summaries
        ),
        "prompt_tokens": prompt_tokens,
        "cache_read_tokens": cache_read_tokens,
        "cache_read_ratio": round(cache_read_tokens / prompt_tokens, 4)
        if prompt_tokens
        else 0.0,
        "non_cached_input_tokens": sum(
            as_int(summary.get("non_cached_input_tokens")) for summary in summaries
        ),
        "completion_tokens": sum(
            as_int(summary.get("completion_tokens")) for summary in summaries
        ),
        "reasoning_tokens": sum(
            as_int(summary.get("reasoning_tokens")) for summary in summaries
        ),
        "aiu_total": aiu_total,
        "max_prompt_tokens": max_prompt_tokens,
        "first_context_tokens": first_context_tokens,
        "last_context_tokens": last_context_tokens,
        "context_growth_tokens": context_growth_tokens,
        "tool_calls": sum(as_int(summary.get("tool_calls")) for summary in summaries),
        "tool_payload_bytes": sum(
            as_int(summary.get("tool_payload_bytes")) for summary in summaries
        ),
        "tool_counts_by_name": dict(sorted(tool_counts_by_name.items())),
        "top_tool_payloads": top_tool_payloads,
        "top_non_cached_spikes": top_sequence_records(
            top_non_cached_spikes, "non_cached_input_tokens"
        ),
        "cache_drop_events": top_sequence_records(
            cache_drop_events, "cache_delta_tokens", reverse=False
        ),
        "payload_to_noncache_candidates": top_sequence_records(
            payload_to_noncache_candidates, "previous_tool_payload_bytes"
        ),
        "retry_like_duplicate_count": len(retry_like_duplicate_records),
        "retry_like_duplicate_records": retry_like_duplicate_records,
        "composition": {
            "system_message_count": sum(
                as_int(
                    read_dict(summary.get("composition")).get("system_message_count")
                )
                for summary in summaries
            ),
            "system_message_total_bytes": sum(
                as_int(
                    read_dict(summary.get("composition")).get(
                        "system_message_total_bytes"
                    )
                )
                for summary in summaries
            ),
            "repeated_system_message_hashes": repeated_system_message_hashes,
            "skill_metadata_block_count": sum(
                as_int(
                    read_dict(summary.get("composition")).get(
                        "skill_metadata_block_count"
                    )
                )
                for summary in summaries
            ),
            "skill_metadata_total_bytes": sum(
                as_int(
                    read_dict(summary.get("composition")).get(
                        "skill_metadata_total_bytes"
                    )
                )
                for summary in summaries
            ),
            "largest_skill_descriptions": sorted(
                skill_descriptions_by_key.values(),
                key=lambda item: (
                    -as_int(item.get("description_bytes")),
                    str(item.get("skill_id")),
                    str(item.get("path")),
                ),
            )[:10],
            "gateway_message_count": sum(
                as_int(
                    read_dict(summary.get("composition")).get("gateway_message_count")
                )
                for summary in summaries
            ),
            "superpowers_message_count": sum(
                as_int(
                    read_dict(summary.get("composition")).get(
                        "superpowers_message_count"
                    )
                )
                for summary in summaries
            ),
            "gateway_superpowers_co_present_count": sum(
                as_int(
                    read_dict(summary.get("composition")).get(
                        "gateway_superpowers_co_present_count"
                    )
                )
                for summary in summaries
            ),
            "duplicate_attachment_paths": [
                {"path": path, "occurrences": count}
                for path, count in sorted(
                    duplicate_attachment_counts.items(),
                    key=lambda item: (-item[1], item[0]),
                )
                if path and count > 1
            ][:25],
        },
    }


def build_report(paths: list[Path]) -> dict[str, object]:
    prompt_summaries: list[dict[str, object]] = []
    unique_exports: dict[str, list[dict[str, object]]] = {}
    prompt_export_count = 0
    unsupported_inputs: list[str] = []

    for path in paths:
        data = load_json(path)
        kind, summaries, snapshot_like_count = summarize_input(path)
        if kind == "prompt-export":
            prompt_export_count += snapshot_like_count
            export_id = stable_identity(data)
            if export_id not in unique_exports and summaries:
                unique_exports[export_id] = summaries
            continue
        unsupported_inputs.append(path.name)

    for summaries in unique_exports.values():
        prompt_summaries.extend(summaries)

    return {
        "prompt_export_count": prompt_export_count,
        "deduped_prompt_export_count": len(unique_exports),
        "unsupported_input_count": len(unsupported_inputs),
        "unsupported_inputs": unsupported_inputs,
        "prompts": prompt_summaries,
        "aggregate": aggregate_summaries(prompt_summaries),
    }


def format_sequence_diagnostic_item(item: dict[str, object]) -> str:
    tool_names = read_list(item.get("previous_tool_names"))
    tools = ", ".join(str(tool_name) for tool_name in tool_names) or "none"
    return (
        f"{item.get('prompt_id', '')}/{item.get('request_id', '')}: "
        f"non-cache {item.get('non_cached_input_tokens', 0)} tokens; "
        f"cache delta {item.get('cache_delta_tokens', 0)}; "
        f"previous tools {tools}; "
        f"previous tool payload {item.get('previous_tool_payload_bytes', 0)} bytes"
    )


def append_sequence_diagnostic_section(
    lines: list[str], title: str, records: list[object]
) -> None:
    lines.append(f"### {title}")
    if not records:
        lines.append("- None")
        return
    for item in records[:5]:
        if isinstance(item, dict):
            lines.append(f"- {format_sequence_diagnostic_item(item)}")


def format_markdown(report: dict[str, object]) -> str:
    aggregate = read_dict(report.get("aggregate"))
    composition = read_dict(aggregate.get("composition"))
    lines = ["# Prompt Export Summary", ""]
    lines.append(
        f"- Prompt exports: {report.get('deduped_prompt_export_count', 0)} deduped from {report.get('prompt_export_count', 0)} inputs"
    )
    lines.append(f"- Unsupported inputs: {report.get('unsupported_input_count', 0)}")
    lines.append(f"- Requests: {aggregate.get('request_count', 0)}")
    lines.append(f"- Prompt tokens: {aggregate.get('prompt_tokens', 0)}")
    lines.append(f"- Cache read tokens: {aggregate.get('cache_read_tokens', 0)}")
    lines.append(f"- Cache read ratio: {aggregate.get('cache_read_ratio', 0.0)}")
    lines.append(
        f"- Non-cached input tokens: {aggregate.get('non_cached_input_tokens', 0)}"
    )
    lines.append(f"- Completion tokens: {aggregate.get('completion_tokens', 0)}")
    lines.append(f"- Reasoning tokens: {aggregate.get('reasoning_tokens', 0)}")
    lines.append(f"- AIU total: {aggregate.get('aiu_total', 0.0)}")
    lines.append(f"- Max prompt tokens: {aggregate.get('max_prompt_tokens', 0)}")
    lines.append(
        f"- Retry-like duplicate records: {aggregate.get('retry_like_duplicate_count', 0)}"
    )
    lines.append("")
    lines.append("## Top Tool Payloads")
    top_tool_payloads = read_list(aggregate.get("top_tool_payloads"))
    if not top_tool_payloads:
        lines.append("- None")
    else:
        for item in top_tool_payloads[:10]:
            if isinstance(item, dict):
                lines.append(
                    f"- {item.get('tool_name', '')}: {item.get('payload_bytes', 0)} bytes across {item.get('call_count', 0)} calls"
                )
    lines.append("")
    lines.append("## Sequence Diagnostics")
    append_sequence_diagnostic_section(
        lines,
        "Top Non-Cached Spikes",
        read_list(aggregate.get("top_non_cached_spikes")),
    )
    append_sequence_diagnostic_section(
        lines,
        "Cache Drop Events",
        read_list(aggregate.get("cache_drop_events")),
    )
    append_sequence_diagnostic_section(
        lines,
        "Payload To Non-Cache Candidates",
        read_list(aggregate.get("payload_to_noncache_candidates")),
    )
    lines.append("")
    lines.append("## Prompt Composition")
    lines.append(f"- System messages: {composition.get('system_message_count', 0)}")
    lines.append(
        f"- System message bytes: {composition.get('system_message_total_bytes', 0)}"
    )
    lines.append(
        f"- Skill metadata blocks: {composition.get('skill_metadata_block_count', 0)}"
    )
    lines.append(
        f"- Skill metadata bytes: {composition.get('skill_metadata_total_bytes', 0)}"
    )
    lines.append(f"- Gateway messages: {composition.get('gateway_message_count', 0)}")
    lines.append(
        f"- Superpowers messages: {composition.get('superpowers_message_count', 0)}"
    )
    lines.append(
        f"- Gateway/superpowers co-present messages: {composition.get('gateway_superpowers_co_present_count', 0)}"
    )
    duplicate_attachment_paths = read_list(
        composition.get("duplicate_attachment_paths")
    )
    lines.append(f"- Duplicate attachment paths: {len(duplicate_attachment_paths)}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    paths = [Path(item) for item in args.inputs]
    try:
        report = build_report(paths)
    except FileNotFoundError as exc:
        print(f"Error: file not found: {exc.filename}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
