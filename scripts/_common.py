"""Shared helpers for the redesign verifiers (stdlib only).

Every checker scans the **working tree** by filesystem traversal, never
`git ls-files`: during the redesign nothing is committed, so a tracked-file
walk would silently skip every file that matters.

Exclusions are the list below and nothing else. They are printed by
`python scripts/_common.py --list-excluded` so a reader can audit them.

Usage from a checker:
    import _common
    root = _common.root_from_args()
    for path in _common.iter_markdown(root):
        ...
"""

from __future__ import annotations

import argparse
import fnmatch
import sys
from pathlib import Path

# Directories skipped during traversal, compared by name or root-relative glob.
EXCLUDED_DIR_NAMES = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist"}
# Root-relative directory globs (never scanned).
EXCLUDED_DIR_GLOBS = [
    "00-engineering-foundations/curriculum/pdf",
]

# Files skipped by every checker, with the reason:
#   .migration/approved-plan.md  - the historical plan, describing the design,
#                                  not part of the learning system
#   foundations/packet/*.md      - the superseded v1 packet, kept verbatim as a
#                                  reference; its links point at the pre-redesign
#                                  layout on purpose and must not be "fixed"
#   templates/*.md               - templates contain <placeholder> links that are
#                                  substituted when instantiated; not real links
# check_citations and check_mapping never skip.
SKIPPED_FILE_GLOBS = [
    ".migration/approved-plan.md",
    "foundations/packet/*.md",
    "templates/*.md",
]

STATUS_LABELS = [
    "Implemented",
    "Partially Implemented",
    "Used but Not Verified",
    "Not Found",
    "Needs Improvement",
    "Not Studied",
    "Studying",
    "Needs Reinforcement",
    "Understood",
    "Demonstrated",
]

# Files allowed to contain status labels (besides progress.md, handled separately).
STATUS_BEARING_FILES = {
    "CONTRIBUTING.md",
    "audits/README.md",
    "audits/register.md",
    "projects/README.md",
}

MAX_REPORTED_FAILURES = 400


def root_from_args(argv: list[str] | None = None) -> Path:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="repository root (default: .)")
    parser.add_argument("--list-excluded", action="store_true", help="print the exclusion list and exit")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if args.list_excluded:
        for name in sorted(EXCLUDED_DIR_NAMES):
            print("dir-name:", name)
        for glob in EXCLUDED_DIR_GLOBS:
            print("dir-glob:", glob)
        for glob in SKIPPED_FILE_GLOBS:
            print("file-glob:", glob)
        for name in sorted(STATUS_BEARING_FILES):
            print("status-allowed:", name)
        sys.exit(0)
    return root


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def _dir_excluded(root: Path, dirpath: Path) -> bool:
    if dirpath.name in EXCLUDED_DIR_NAMES:
        return True
    rel = _rel(root, dirpath)
    return any(fnmatch.fnmatch(rel, glob) for glob in EXCLUDED_DIR_GLOBS)


def iter_markdown(root: Path):
    """Yield every .md file under root, by filesystem walk."""
    for dirpath, dirnames, filenames in _walk(root):
        for name in filenames:
            if name.lower().endswith(".md"):
                yield dirpath / name


def _walk(root: Path):
    stack = [root]
    while stack:
        dirpath = stack.pop()
        dirnames = []
        filenames = []
        try:
            entries = list(dirpath.iterdir())
        except PermissionError:
            continue
        for entry in entries:
            if entry.is_dir() and not entry.is_symlink():
                if not _dir_excluded(root, entry):
                    dirnames.append(entry.name)
            elif entry.is_file():
                filenames.append(entry.name)
        yield dirpath, dirnames, filenames
        stack.extend(dirpath / d for d in dirnames)


def is_skipped_file(root: Path, path: Path) -> bool:
    rel = _rel(root, path)
    return any(fnmatch.fnmatch(rel, glob) for glob in SKIPPED_FILE_GLOBS)


def strip_backticks(line: str) -> str:
    return line.replace("`", "")


def report(name: str, failures: list[str], checked: int) -> int:
    """Print failures and a summary line; return the process exit code."""
    for line in failures[:MAX_REPORTED_FAILURES]:
        print(f"FAIL {line}")
    if len(failures) > MAX_REPORTED_FAILURES:
        print(f"... {len(failures) - MAX_REPORTED_FAILURES} more failures not shown")
    status = "FAIL" if failures else "PASS"
    print(f"{status} {name}: {len(failures)} failure(s), {checked} item(s) checked")
    return 1 if failures else 0


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")
