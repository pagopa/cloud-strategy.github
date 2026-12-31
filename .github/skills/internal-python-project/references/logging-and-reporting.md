# Python Project Logging And Reporting

Load this reference when project code needs structured logging, typed results,
adapter-owned rendering, or a clear JSON/data versus human-output boundary.

## Boundary

- Project internals expose typed results, domain events, DTOs, return values,
  exceptions, or framework contracts.
- Importable modules use standard or framework-native logging. Keep events
  neutral, structured when useful, and searchable in production.
- Human-facing rendering belongs to a CLI, admin, report, or delivery adapter.
- JSON, API responses, events, and exported files stay plain data without
  `rich`, emoji, color, panels, or tables.

## Logging shape

In this example, each non-blank line is one record. The function writes the
records, skips blank lines, and logs the real counts.

```python
import logging
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ImportSummary:
    imported_count: int
    skipped_count: int
    output_path: Path


def import_records(source_path: Path, output_path: Path) -> ImportSummary:
    logger.info(
        "records_import_started",
        extra={"source_path": source_path.as_posix()},
    )
    with source_path.open(encoding="utf-8") as source:
        lines = source.readlines()
    records = [line for line in lines if line.strip()]
    output_path.write_text("".join(records), encoding="utf-8")
    summary = ImportSummary(len(records), len(lines) - len(records), output_path)
    logger.info(
        "records_import_completed",
        extra={
            "imported_count": summary.imported_count,
            "skipped_count": summary.skipped_count,
        },
    )
    return summary
```

## Adapter rendering

Adapters translate results into the boundary's output contract. The JSON
adapter returns plain data; the human adapter depends on a small reporter
protocol that the CLI owns, and may implement it with `rich` when the CLI
contract owns that dependency.

```python
from collections.abc import Mapping, Sequence
from typing import Protocol


class SummaryReporter(Protocol):
    def summary(
        self,
        *,
        status: str,
        counts: Mapping[str, int],
        produced_files: Sequence[Path],
    ) -> None: ...


def summary_to_json(summary: ImportSummary) -> dict[str, object]:
    return {
        "imported_count": summary.imported_count,
        "skipped_count": summary.skipped_count,
        "output_path": summary.output_path.as_posix(),
    }


def render_human_summary(summary: ImportSummary, reporter: SummaryReporter) -> None:
    reporter.summary(
        status="completed",
        counts={"imported": summary.imported_count, "skipped": summary.skipped_count},
        produced_files=[summary.output_path],
    )
```

## Review checklist

- Does core code return typed results or framework responses instead of printing?
- Are logs searchable without terminal formatting?
- Is machine-readable output plain data?
- If `rich` appears, is it isolated to a human-facing CLI adapter?
- If the change added `rich` to the declared dependencies, does the final report
  give the reason?
