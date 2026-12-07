"""Regenerate each domain README's topic table from curriculum/inventory.md.

Run after any inventory edit so the ten tables never disagree with the single
source of truth. Writes only curriculum/*/README.md; it never touches other
files. It preserves each README's prose sections and replaces only the
`## Topics` table and the three mix lines.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

import _common

DOMAINS = {
    "Dat": "01-database",
    "Bac": "02-backend",
    "Arc": "03-architecture",
    "Tes": "04-testing",
    "Sec": "05-security",
    "Dev": "06-devops",
    "Rel": "07-reliability",
    "Per": "08-performance",
    "Pro": "09-production",
    "Sys": "10-system-design",
}
SELECT = "Ordered as the curriculum introduces them"


def main() -> int:
    root = _common.root_from_args()
    text = _common.read_text(root / "curriculum" / "inventory.md")
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in text.split("\n")
        if re.match(r"^\| [A-Z][a-z]{2}-\d{3} \|", line)
    ]
    if len(rows) != 166:
        print(f"FAIL refresh_domain_readmes: {len(rows)} inventory rows, expected 166")
        return 1
    for prefix, slug in DOMAINS.items():
        sub = [row for row in rows if row[0].startswith(prefix + "-")]
        path = root / "curriculum" / slug / "README.md"
        lines = _common.read_text(path).split("\n")
        table_start = next(i for i, line in enumerate(lines) if line.startswith("| ID | Topic |"))
        section_start = next(i for i, line in enumerate(lines) if SELECT in line)
        next_section = next(
            (i for i in range(table_start, len(lines)) if lines[i].startswith("## What gets written")),
            len(lines),
        )
        header = lines[:table_start]
        footer = lines[next_section:]
        tiers = Counter(row[3] for row in sub)
        phases = Counter(row[4] for row in sub)
        evidence = Counter(row[6] for row in sub)
        table = [
            "| ID | Topic | Tier | Phase | Objective | In my repositories |",
            "|---|---|---|---|---|---|",
        ]
        table += [f"| {r[0]} | {r[1]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |" for r in sub]
        mix = [
            "",
            f"**Tier mix:** Core {tiers.get('Core', 0)} · Supporting {tiers.get('Supporting', 0)} · Advanced {tiers.get('Advanced', 0)}.",
            "**Phase mix:** " + " · ".join(f"Phase {k}: {v}" for k, v in sorted(phases.items())) + ".",
            "**Evidence mix:** " + " · ".join(f"{k}: {v}" for k, v in sorted(evidence.items())) + ".",
            "",
        ]
        path.write_text("\n".join(header + table + mix + footer), encoding="utf-8", newline="")
        print(f"refreshed {slug}: {len(sub)} rows, Core {tiers.get('Core', 0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
