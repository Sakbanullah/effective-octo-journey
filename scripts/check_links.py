"""Every relative Markdown link must resolve to an existing file or directory.

Only inline links `[text](target)` are checked. Anchors (`#...`), absolute
URLs, `mailto:`, and targets in angle brackets are ignored. A target with a
`#fragment` is checked without the fragment. Directory targets must exist.

This checker SKIPS the superseded v1 packet, the historical approved plan and
the templates (see _common.SKIPPED_FILE_GLOBS): their links point at the
pre-redesign layout or contain `<placeholder>` segments on purpose.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

import _common

LINK_RE = re.compile(r"!?\[[^\]]*\]\((?P<target>[^)]+)\)")


def check(root: Path) -> tuple[list[str], int]:
    failures: list[str] = []
    checked = 0
    for path in _common.iter_markdown(root):
        if _common.is_skipped_file(root, path):
            continue
        text = _common.read_text(path)
        for lineno, line in enumerate(text.splitlines(), start=1):
            for match in LINK_RE.finditer(line):
                target = match.group("target").strip()
                if target.startswith("<") and target.endswith(">"):
                    target = target[1:-1].strip()
                if not target or target.startswith(("#", "http://", "https://", "mailto:", "tel:")):
                    continue
                checked += 1
                target_path = unquote(target.split("#", 1)[0])
                if not target_path:
                    continue
                resolved = (path.parent / target_path).resolve()
                rel = path.relative_to(root).as_posix()
                if not resolved.exists():
                    failures.append(f"{rel}:{lineno}: missing link target -> {target}")
    return failures, checked


def main() -> int:
    root = _common.root_from_args()
    failures, checked = check(root)
    return _common.report("check_links", failures, checked)


if __name__ == "__main__":
    sys.exit(main())
