"""One-off link repair for the 2026-12-07 migration (kept for the record).

Rewrites links that pointed at the pre-redesign layout so they resolve after
the move: legacy domain directories -> curriculum domains, project-case-studies
-> projects/case-studies, experiments/benchmarks/notes -> evidence/, study-packets
-> packet, the answer key and the packet from foundations/curriculum, and drops
fragments from cross-document links (the checker resolves files; anchors move
with content).

Run: python scripts/fix_links.py --root .
"""

from __future__ import annotations

import glob
import os
import re
import sys
from pathlib import Path

import _common

LEGACY_DOMAINS = {
    "01-programming-languages-and-runtimes": "03-architecture",
    "02-computer-networking": "02-backend",
    "03-http-and-api-engineering": "02-backend",
    "04-database-engineering": "01-database",
    "05-caching-systems": "08-performance",
    "06-concurrency-and-parallelism": "07-reliability",
    "07-messaging-and-event-driven-systems": "02-backend",
    "08-security-engineering": "05-security",
    "09-software-architecture": "03-architecture",
    "10-distributed-systems": "10-system-design",
    "11-reliability-engineering": "07-reliability",
    "12-testing-engineering": "04-testing",
    "13-performance-and-observability": "08-performance",
    "14-infrastructure-and-devops": "06-devops",
}

CASE_STUDY_RE = re.compile(r"case-studies/(agroledger|gawe|tryoutsim|raccoon-coffee)/[\w-]+\.md")

# Exact replacements per file (source text -> target text), checked literally.
EXACT: dict[str, list[tuple[str, str]]] = {
    "foundations/README.md": [
        ("](../../README.md)", "](../../README.md)"),
        ("](phase-0-answers.md)", "](curriculum/phase-0-answers.md)"),
        ("](../projects/raccoon-coffee/README.md)", "](../projects/case-studies/raccoon-coffee.md)"),
        ("](../projects/ENGINEERING-KNOWLEDGE-GAPS.md)", "](../progress.md)"),
    ],
    "projects/README.md": [("](./progress.md)", "](../progress.md)"),
}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def rewrite(rel: str, text: str) -> str:
    prefix = "../" * rel.count("/")
    for a, b in EXACT.get(rel, []):
        text = text.replace(a, b)
    if rel.startswith("foundations/curriculum/"):
        text = text.replace("](packet/phase-0-foundations.md", "](../packet/phase-0-foundations.md")
        text = text.replace("](../study-packets/", "](../packet/")
    text = text.replace("study-packets/phase-0-foundations", "packet/phase-0-foundations")
    text = re.sub(r"\]\((?:\.\./)*projects/PROJECT-ENGINEERING-MATRIX\.md\)", f"]({prefix}projects/README.md)", text)
    text = re.sub(r"\]\((?:\.\./)*ENGINEERING-KNOWLEDGE-GAPS\.md\)", f"]({prefix}progress.md)", text)
    text = re.sub(r"\]\((?:\.\./)*project-case-studies/", f"]({prefix}projects/case-studies/", text)
    text = re.sub(r"\]\((?:\.\./)*(experiments|benchmarks|notes)/", lambda m: f"]({prefix}evidence/{m.group(1)}/", text)
    text = re.sub(
        r"\]\((?:\.\./)*([0-9]{2}-[a-z-]+)/README\.md(#[^)]*)?\)",
        lambda m: f"]({prefix}{LEGACY_DOMAINS.get(m.group(1), 'curriculum')}/README.md)",
        text,
    )
    text = CASE_STUDY_RE.sub(r"case-studies/\1.md", text)
    text = re.sub(r"\]\(([^)#]+\.md)#[^)]+\)", r"](\1)", text)
    return text


def main() -> int:
    root = Path(_common.root_from_args())
    targets = (
        sorted(glob.glob(str(root / "curriculum" / "**" / "*.md"), recursive=True))
        + sorted(glob.glob(str(root / "foundations" / "**" / "*.md"), recursive=True))
        + sorted(glob.glob(str(root / "evidence" / "**" / "*.md"), recursive=True))
        + sorted(glob.glob(str(root / "projects" / "**" / "*.md"), recursive=True))
        + sorted(glob.glob(str(root / "audits" / "*.md")))
        + [str(root / name) for name in ("README.md", "ROADMAP.md", "progress.md", "AGENTS.md", "CONTRIBUTING.md")]
    )
    changed = 0
    for target in targets:
        path = Path(target)
        if "packet" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        text = _read(path)
        new = rewrite(rel, text)
        if new != text:
            path.write_text(new, encoding="utf-8", newline="")
            changed += 1
    print(f"PASS fix_links: {changed} file(s) rewritten, {len(targets)} scanned")
    return 0


if __name__ == "__main__":
    sys.exit(main())
