"""Parse ACTION-PLAN.md into structured tasks for agent routing."""

from __future__ import annotations

import re
from pathlib import Path

from agentic_seo.state import Task


PHASE_HEADING = re.compile(r"^## Phase (\d+)", re.MULTILINE)
TABLE_ROW = re.compile(
    r"^\|\s*(P\d+)\s*\|\s*(.+?)\s*\|\s*([\w\-,\s]+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|",
    re.MULTILINE,
)
FINDING_IDS = re.compile(r"F-[A-Z]\d+")


def _slugify(text: str, prefix: str, index: int) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]
    return f"{prefix}-{index:02d}-{slug}"


def parse_action_plan(path: Path, phase_filter: int | None = None) -> list[Task]:
    content = path.read_text(encoding="utf-8")
    tasks: list[Task] = []
    current_phase = 0
    task_index = 0

    for line in content.splitlines():
        phase_match = PHASE_HEADING.match(line)
        if phase_match:
            current_phase = int(phase_match.group(1))
            continue

        if not line.startswith("| P"):
            continue
        if line.startswith("| Priority"):
            continue
        if re.match(r"^\|\s*-+\s*\|", line):
            continue

        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 6:
            continue

        priority, action, findings_raw, owner, effort, task_type = cells[:6]
        if owner not in {"SEO Lead", "Web Developer", "Content Marketing", "DevOps / Hosting"}:
            continue

        if phase_filter is not None and current_phase != phase_filter:
            continue

        findings = FINDING_IDS.findall(findings_raw)
        task_index += 1
        tasks.append(
            Task(
                id=_slugify(action, f"p{current_phase}", task_index),
                priority=priority,
                action=action,
                findings=findings,
                owner=owner,  # type: ignore[arg-type]
                effort=effort,
                task_type=task_type,
                phase=current_phase,
            )
        )

    return tasks


def load_audit_context(path: Path, max_chars: int = 12000) -> str:
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8")
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n\n[... truncated for context window ...]"
