"""Regenerate `.migration/topics-source.md` from the verbatim spec.

Line boundaries come from `.migration/domain-map.md` (the first line of each
domain's first topic, 1-based, in `user-spec-verbatim.md`) plus the last topic
line. The total is asserted against EXPECTED_TOTAL so a corrupted or reflowed
spec fails loudly instead of quietly yielding fewer topics.

This is the only script in scripts/ that writes a file, and it only writes
`.migration/topics-source.md`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import _common

EXPECTED_TOTAL = 166

DOMAIN_NAMES = [
    "Database Engineering",
    "Backend Engineering",
    "Software Architecture & Design",
    "Testing & Quality Engineering",
    "Cybersecurity",
    "DevOps & CI/CD",
    "Reliability Engineering",
    "Performance & Scalability",
    "Production Engineering & Observability",
    "System Design & Engineering Judgment",
]


def read_boundaries(root: Path) -> tuple[list[int], int]:
    text = _common.read_text(root / ".migration" / "domain-map.md")
    match = re.search(r"`([0-9, ]+)`;\s*the last topic is line `(\d+)`", text)
    if not match:
        raise SystemExit("FAIL build_topic_list: boundaries line not found in .migration/domain-map.md")
    starts = [int(part) for part in match.group(1).split(",")]
    last = int(match.group(2))
    if len(starts) != len(DOMAIN_NAMES):
        raise SystemExit(f"FAIL build_topic_list: {len(starts)} boundaries for {len(DOMAIN_NAMES)} domains")
    return starts, last


def build(root: Path) -> str:
    starts, last = read_boundaries(root)
    lines = _common.read_text(root / ".migration" / "user-spec-verbatim.md").split("\n")
    out = ["# Authoritative topic list — extracted verbatim from .migration/user-spec-verbatim.md", ""]
    total = 0
    for index, (start, name) in enumerate(zip(starts, DOMAIN_NAMES)):
        end = starts[index + 1] - 1 if index + 1 < len(starts) else last
        items = [line[2:].strip() for line in lines[start - 1 : end] if line.startswith("- ")]
        total += len(items)
        out.append(f"## {index + 1}. {name} ({len(items)} topics)")
        out.extend(f"- {item}" for item in items)
        out.append("")
    additions = root / ".migration" / "topic-additions.md"
    if additions.exists():
        rows = re.findall(
            r"^\| [A-Z][a-z]{2}-\d{3} \| ([^|]+?) \| ([^|]+?) \|", additions.read_text(encoding="utf-8"), re.M
        )
        by_domain: dict[str, list[str]] = {}
        for topic, domain in rows:
            by_domain.setdefault(domain.strip(), []).append(topic.strip())
        for name in DOMAIN_NAMES:
            if name in by_domain:
                out.append(f"## {name} — approved additions (2026-12-07) ({len(by_domain[name])} topics)")
                out.extend(f"- {topic}" for topic in by_domain[name])
                out.append("")
                total += len(by_domain[name])
    out.append(f"total topics: {total}")
    return "\n".join(out) + "\n"


def main() -> int:
    root = _common.root_from_args()
    content = build(root)
    total = int(re.search(r"total topics: (\d+)", content).group(1))
    target = root / ".migration" / "topics-source.md"
    additions = root / ".migration" / "topic-additions.md"
    if not additions.exists():
        print("FAIL build_topic_list: .migration/topic-additions.md missing")
        return 1
    total = int(re.search(r"total topics: (\d+)", content).group(1))
    if total != EXPECTED_TOTAL:
        print(f"FAIL build_topic_list: spec + additions = {total} != {EXPECTED_TOTAL}")
        return 1
    previous = target.read_text(encoding="utf-8") if target.exists() else ""
    target.write_text(content, encoding="utf-8", newline="")
    changed = "written" if previous != content else "unchanged"
    print(f"PASS build_topic_list: {total} topics, {changed} {target.relative_to(root).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
