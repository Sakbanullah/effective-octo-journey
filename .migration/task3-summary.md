# Task 3 — source inventory, migration record, audit normalisation, reconciliation

Nothing was moved, deleted, rewritten or committed. The five reference repositories were only read (Task 2).

## Deliverables

| file | content |
|---|---|
| `.migration/source-file-list.txt` | the 83 tracked + untracked source files that the redesign touches (excludes `.migration/`, `scripts/`, `docs/superpowers/`, generated PDFs, `__pycache__`) |
| `.migration/record.md` | one row per source file: path, bytes, sha256, destination, headings to preserve, `Verified in destination = pending`; plus the six pre-recorded move rules and three item groups flagged for the Task 7 gate |
| `.migration/audit-normalization.md` | the full specification: rules, canonical block format, per-finding action list built from a measured field-completeness scan, register corrections, and the reconciliation template |

## Source inventory (83 files)

| group | files | destination |
|---|---|---|
| `.redesign/` | 8 | 5 → `audits/<repo>.md`, 1 → `audits/register.md`, 1 → `projects/README.md`, 1 → `.migration/approved-plan.md` |
| `00-engineering-foundations/` | 21 | `foundations/` (curriculum, packet, git-workflow, two build scripts) |
| Legacy domain dirs `01-…-14-…/` | 15 (+1 retry topic) | 14 READMEs → ten `curriculum/NN-domain/README.md` (content merged per the domain map); retry topic → `curriculum/07-reliability/` |
| `project-case-studies/` | 21 | 18 sub-files → 5 `projects/case-studies/<repo>.md`; matrix → `projects/README.md`; gaps → `progress.md`; index → `projects/README.md` |
| `experiments/`, `benchmarks/`, `notes/` | 5 | `evidence/` |
| `projects/README.md` | 1 | `projects/README.md` (merged) |
| `templates/` | 5 | in place (`learning-topic.md` rewritten in Task 5) |
| `references/` | 2 | unchanged |
| root docs | `README.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `AGENTS.md`, `.gitignore`, `LICENSE` | rewritten/edited in place (Tasks 10–11), `.gitignore` LICENCE unchanged |

Every row carries a sha256 so a Task 7 deletion can be checked against the exact bytes recorded here.

## Audit normalisation specification (summary)

- 18 of 44 findings are already complete. 26 need fields added.
- The biggest gaps: `AGRO-12`, `RC-06`, `TS-06` are not finding-shaped at all (stub notes); `TS-01…TS-06` were reconstructed from a lost subagent hand-back and lost their line cites.
- Rules: no invented values; `unresolved — reason` where a value cannot be established; `to verify` for evidence that must be re-run; the original text of every stub kept as `Original note`; **no splitting**, no merging.
- Originals are preserved in `audits/_originals/` before any edit, and the register is copied unchanged first.
- The register's **manual-verification list is separated** from the findings table. It repeats five existing IDs; it creates no new findings.

## Reconciliation (rehearsed on `.redesign/`, actual numbers)

Run against the originals now, so the Task 7 result can be compared with it:

| measure | value |
|---|---|
| register rows starting `\| <ID> \|` in the findings table | 44 |
| distinct finding IDs in register | 44 |
| `### <ID>` blocks across the five audit reports | 44 |
| IDs in register but not in reports | 0 |
| IDs in reports but not in register | 0 |
| IDs split | 0 |
| IDs merged | 0 |
| manual-verification rows (outside findings) | 5 (BAPAS-02, BAPAS-09, GAWE-02, GAWE-06, TS-03) |
| register rows malformed (3 cells, list rows) | 5 |
| classification outside vocabulary | 2 (RC-05, RC-06) |
| blocks missing Classification / Severity / Confidence / Learning / Evidence | 3 / 3 / 5 / 5 / 21 |

These were measured with the same logic as `scripts/check_mapping.py` plus a field scan; the exact per-ID lists are in `audit-normalization.md`.

## Not done in Task 3

- No file moved, no audit edited, no register changed.
- The Task 2 checker failures are preserved as the baseline, not fixed.
