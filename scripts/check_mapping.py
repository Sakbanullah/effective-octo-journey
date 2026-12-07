"""The 44 findings must survive promotion intact.

Checks, against `audits/` (the promoted location) with a fallback to
`.redesign/` only while Task 7's promotion has not happened:

1. The same ID set appears in `register.md` rows and as `### <ID> - ...`
   headings in the per-repo reports.
2. The set is exactly the 44 IDs listed below (a frozen list - a dropped or
   invented ID fails).
3. Every register row has a non-empty Classification and Severity from the
   allowed vocabularies.
4. Every report block has `**Classification:**`, `**Severity:**` and
   `**Confidence:**` lines (TS-01..TS-06 blocks are reconstructed summaries
   that use a `- **Classification:**` list form; both forms are accepted).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

FROZEN_IDS = {
    *(f"AGRO-{n:02d}" for n in range(1, 14)),
    *(f"BAPAS-{n:02d}" for n in range(1, 13)),
    *(f"GAWE-{n:02d}" for n in range(1, 8)),
    *(f"RC-{n:02d}" for n in range(1, 7)),
    *(f"TS-{n:02d}" for n in range(1, 7)),
}

CLASSIFICATIONS = {
    "Confirmed Bug",
    "Confirmed Vulnerability",
    "Design Weakness",
    "Potential Issue",
    "Missing Safeguard",
    "Improvement Opportunity",
}

SEVERITIES = {"Critical", "High", "Medium", "Low", "Informational"}

HEADING_RE = re.compile(r"^###\s+(?P<id>[A-Z]+-\d+)\b", re.M)
ROW_RE = re.compile(r"^\|\s*(?P<id>[A-Z]+-\d+)\s*\|(?P<rest>.*)$", re.M)
BLOCK_CLASS_RE = re.compile(r"^\W*\*\*Classification:\*\*\s*\**\s*(?P<value>[^*,\n]+)")
BLOCK_SEV_RE = re.compile(r"^\W*\*\*Severity:\*\*\s*\**\s*(?P<value>[^*,\n]+)")
BLOCK_CONF_RE = re.compile(r"^\W*\*\*Confidence:\*\*\s*\**\s*(?P<value>[^*,\n]+)")


def locate(root: Path) -> tuple[Path, list[Path]]:
    """Prefer the promoted audits/ location; fall back to .redesign/ before promotion."""
    register = root / "audits" / "register.md"
    if register.exists():
        reports = sorted(p for p in (root / "audits").glob("*.md") if p.name not in {"README.md", "register.md"})
        return register, reports
    redesign = root / ".redesign"
    if (redesign / "bug-register.md").exists():
        return redesign / "bug-register.md", sorted(redesign.glob("audit-*.md"))
    raise SystemExit("FAIL check_mapping: neither audits/register.md nor .redesign/bug-register.md found")


def blocks(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    positions = [(m.group("id"), m.start()) for m in HEADING_RE.finditer(text)]
    for index, (finding_id, start) in enumerate(positions):
        end = positions[index + 1][1] if index + 1 < len(positions) else len(text)
        found[finding_id] = text[start:end]
    return found


def field(block: str, pattern: re.Pattern[str]) -> str | None:
    for line in block.splitlines():
        match = pattern.match(line)
        if match:
            return match.group("value").strip()
    return None


def check(root: Path) -> tuple[list[str], int]:
    register_path, report_paths = locate(root)
    failures: list[str] = []
    register_rows: dict[str, str] = {}
    for match in ROW_RE.finditer(_common.read_text(register_path)):
        register_rows[match.group("id")] = match.group("rest")

    report_ids: dict[str, list[str]] = {}
    for path in report_paths:
        rel = path.relative_to(root).as_posix()
        for finding_id, block in blocks(_common.read_text(path)).items():
            report_ids.setdefault(finding_id, []).append(rel)
            for label, pattern in (("Classification", BLOCK_CLASS_RE), ("Severity", BLOCK_SEV_RE), ("Confidence", BLOCK_CONF_RE)):
                if field(block, pattern) is None:
                    failures.append(f"{rel}: {finding_id} block lacks {label}")

    for finding_id, where in sorted(report_ids.items()):
        if len(where) > 1:
            failures.append(f"{finding_id} appears in more than one report: {', '.join(where)}")
        if finding_id not in register_rows:
            failures.append(f"{finding_id} in {where[0]} but not in {register_path.name}")

    for finding_id, rest in sorted(register_rows.items()):
        cells = [cell.strip() for cell in rest.split("|")]
        if len(cells) < 5:
            failures.append(f"{finding_id}: register row has {len(cells)} cells, expected >= 6")
            continue
        classification, severity = cells[2], cells[3].strip("* ")
        if not any(classification.startswith(value) for value in CLASSIFICATIONS):
            failures.append(f"{finding_id}: classification '{classification}' not in vocabulary")
        if not any(severity.startswith(value) for value in SEVERITIES):
            failures.append(f"{finding_id}: severity '{severity}' not in vocabulary")
        if finding_id not in report_ids:
            failures.append(f"{finding_id} in register but no report block")

    if set(register_rows) != FROZEN_IDS:
        missing = sorted(FROZEN_IDS - set(register_rows))
        extra = sorted(set(register_rows) - FROZEN_IDS)
        if missing:
            failures.append(f"register missing frozen IDs: {', '.join(missing)}")
        if extra:
            failures.append(f"register has IDs outside the frozen 44: {', '.join(extra)}")

    checked = len(register_rows) + sum(len(ids) for ids in report_ids.values())
    return failures, checked


def main() -> int:
    root = _common.root_from_args()
    failures, checked = check(root)
    return _common.report("check_mapping", failures, checked)


if __name__ == "__main__":
    sys.exit(main())
