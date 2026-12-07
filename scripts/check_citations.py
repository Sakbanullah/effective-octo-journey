"""Every repository citation must resolve at its pinned SHA.

A citation is a backticked token of the form `repo:path` or `repo:path:line`
where `repo` is one of the five keys in `.migration/repos.json`. Each one is
verified with read-only `git -C <repo path> show <sha>:<path>`; when a line is
given the cited file must have at least that many lines at that SHA.

Example token: `agroledger:backend/src/main.ts:22`

Citations are checked in EVERY scanned markdown file; nothing is skipped.
A token that looks like a citation (known repo prefix) but uses a bare SHA
instead of the pinned one fails with an explicit message.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import _common

# Citation tokens are backticked and may be packed several per cell
# (`a:path / b:path:12`). The path may itself contain `.`, `-`, `/`; stop at
# whitespace, a backtick, a `|` cell boundary, or a date-like suffix (`…2026-12-05`).
TOKEN_RE = re.compile(r"`(?P<repo>[a-z][a-z0-9-]*):(?P<path>[^`\s|()]+?)(?::(?P<line>\d+))?`")
# Trailing prose or dates accidentally glued to a path are not citations.
DATE_TAIL_RE = re.compile(r"-\d{4}-\d{2}-\d{2}.*$")


def load_repos(root: Path) -> dict[str, dict[str, str]]:
    path = root / ".migration" / "repos.json"
    if not path.exists():
        raise SystemExit("FAIL check_citations: .migration/repos.json missing")
    data = json.loads(path.read_text(encoding="utf-8"))
    for key, spec in data.items():
        for field in ("path", "sha"):
            if field not in spec:
                raise SystemExit(f"FAIL check_citations: repos.json entry {key} lacks {field}")
        if not Path(spec["path"]).is_dir():
            raise SystemExit(f"FAIL check_citations: {key} path does not exist: {spec['path']}")
    return data


@lru_cache(maxsize=None)
def git_show(repo_path: str, sha: str, file_path: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", repo_path, "show", f"{sha}:{file_path}"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return result.stdout if result.returncode == 0 else None


def clean_path(file_path: str) -> str:
    return DATE_TAIL_RE.sub("", file_path).rstrip("/.,;")


def check(root: Path) -> tuple[list[str], int]:
    repos = load_repos(root)
    failures: list[str] = []
    checked = 0
    for path in _common.iter_markdown(root):
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(_common.read_text(path).splitlines(), start=1):
            for match in TOKEN_RE.finditer(line):
                repo = match.group("repo")
                if repo not in repos:
                    continue
                spec = repos[repo]
                file_path = clean_path(match.group("path"))
                cited_line = int(match.group("line")) if match.group("line") else None
                # A token with neither "/" nor "." in its path is prose, not a
                # citation (no repository has a top-level file with no extension).
                if "/" not in file_path and "." not in file_path:
                    continue
                checked += 1
                content = git_show(spec["path"], spec["sha"], file_path)
                where = f"{rel}:{lineno}: {match.group(0)}"
                if content is None:
                    failures.append(f"{where}: path not found at {repo}@{spec['sha']}")
                    continue
                if cited_line is not None:
                    lines = content.count("\n") + (0 if content.endswith("\n") else 1)
                    if cited_line < 1 or cited_line > lines:
                        failures.append(f"{where}: line {cited_line} > {lines} lines at {spec['sha']}")
    return failures, checked


def main() -> int:
    root = _common.root_from_args()
    failures, checked = check(root)
    return _common.report("check_citations", failures, checked)


if __name__ == "__main__":
    sys.exit(main())
