"""Every one of the 157 source topics must appear in the curriculum inventory.

Source of truth is `.migration/topics-source.md` (ASCII case-insensitive
substring match after normalising whitespace, punctuation around `&`, `/` and
hyphens). The destination is `curriculum/inventory.md`.

Before Task 4 creates the inventory this checker FAILS with a message that
says the inventory is missing - that is the expected pre-migration state and
must not be papered over.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

NORMALISE_RE = re.compile(r"[^a-z0-9]+")


def normalise(text: str) -> str:
    return NORMALISE_RE.sub(" ", text.lower()).strip()


def source_topics(root: Path) -> list[str]:
    lines = _common.read_text(root / ".migration" / "topics-source.md").splitlines()
    return [line[2:].strip() for line in lines if line.startswith("- ")]


def inventory_rows(root: Path) -> list[str]:
    path = root / "curriculum" / "inventory.md"
    if not path.exists():
        return []
    rows = []
    for line in _common.read_text(path).splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells or set("".join(cells)) <= set("-: "):
            continue
        if cells[0].lower() in {"#", "no", "id"}:
            continue
        rows.append(cells[1] if len(cells) >= 2 else cells[0])
    return rows


def check(root: Path) -> tuple[list[str], int]:
    topics = source_topics(root)
    rows = inventory_rows(root)
    if not rows:
        return ["curriculum/inventory.md missing or has no topic rows (expected before Task 4)"], len(topics)
    haystack = [normalise(row) for row in rows]
    failures = [
        f"topic not found in curriculum/inventory.md: {topic}"
        for topic in topics
        if not any(normalise(topic) in row for row in haystack)
    ]
    return failures, len(topics)


def main() -> int:
    root = _common.root_from_args()
    failures, checked = check(root)
    return _common.report("check_coverage", failures, checked)


if __name__ == "__main__":
    sys.exit(main())
