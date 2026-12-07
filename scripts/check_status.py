"""Status labels may appear only where the system intends them.

A "status use" is a status label (_common.STATUS_LABELS) at the start of a
table cell (`| Implemented |`, `| **Needs Improvement** |`) or directly after
a bold `Status:` marker (`**Status:** In Progress`, `**Status:** Implemented`).
A label merely mentioned in prose (e.g. "the word `Understood` means ...") is
not counted - definitions have to be writable somewhere and this rule keeps
the check precise.

Allowed locations:
  * progress.md                  - the single status file
  * CONTRIBUTING.md, audits/README.md, audits/register.md, projects/README.md
                                 - definition/legend files
  * audits/*.md                  - each finding carries its own severity,
                                   classification and (where relevant) status
  * foundations/**               - Phase 0 is preserved verbatim, labels included
  * .migration/**                - the historical record

Everything else (README.md, ROADMAP.md, curriculum/**, templates/**, docs/**,
scripts/**) fails if it carries a status use.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

CELL_RE = re.compile(
    r"^\s*\|?\s*\**\s*(" + "|".join(re.escape(label) for label in _common.STATUS_LABELS) + r")\s*\**\s*(\||$)"
)
STATUS_MARKER_RE = re.compile(
    r"\*\*Status:?\*\*\s*\**\s*(" + "|".join(re.escape(label) for label in _common.STATUS_LABELS) + r")"
)


def allowed(root: Path, path: Path) -> bool:
    rel = path.relative_to(root).as_posix()
    if rel == "progress.md":
        return True
    if rel in _common.STATUS_BEARING_FILES:
        return True
    if rel.startswith("audits/"):
        return True
    if rel.startswith("foundations/"):
        return True
    if rel.startswith(".migration/"):
        return True
    # The inventory defines the five implementation values in a legend table;
    # each row's own `| Implementation |` cell (column 7) holds the value itself.
    if rel == "curriculum/inventory.md":
        return True
    return False


def check(root: Path) -> tuple[list[str], int]:
    failures: list[str] = []
    checked = 0
    for path in _common.iter_markdown(root):
        if allowed(root, path):
            continue
        rel = path.relative_to(root).as_posix()
        checked += 1
        for lineno, line in enumerate(_common.read_text(path).splitlines(), start=1):
            stripped = _common.strip_backticks(line)
            if CELL_RE.match(stripped) or STATUS_MARKER_RE.search(stripped):
                failures.append(f"{rel}:{lineno}: status use outside progress.md -> {line.strip()[:120]}")
    return failures, checked


def main() -> int:
    root = _common.root_from_args()
    failures, checked = check(root)
    return _common.report("check_status", failures, checked)


if __name__ == "__main__":
    sys.exit(main())
