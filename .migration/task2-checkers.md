# Task 2 record — verifier scripts

Created 2026-12-07. Nothing was moved or deleted; no reference repository was touched; no git operation wrote to index, stash or history. The only file any script writes is `.migration/topics-source.md` (and only when its content changes).

## Files created

| file | role |
|---|---|
| `scripts/_common.py` | filesystem markdown walk, documented exclusions, status-label list, shared reporting |
| `scripts/build_topic_list.py` | regenerates `.migration/topics-source.md` from the boundaries in `.migration/domain-map.md`; fails unless total = 157 |
| `scripts/check_links.py` | relative markdown links resolve |
| `scripts/check_citations.py` | `repo:path[:line]` tokens resolve at the pinned SHA via `git show` |
| `scripts/check_status.py` | status labels only where the system allows them |
| `scripts/check_mapping.py` | 44 frozen finding IDs: register ↔ report blocks, classification/severity/confidence present |
| `scripts/check_coverage.py` | all 157 topics present in `curriculum/inventory.md` |
| `.migration/repos.json` | five repo paths + pinned SHAs (read-only use) |
| `.migration/domain-map.md` (edited) | added the explicit line-boundary list the build script reads |

## Documented exclusions (`python scripts/_common.py --list-excluded`)

- dir names: `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`, `dist`
- dir glob: `00-engineering-foundations/curriculum/pdf` (generated PDFs, git-ignored)
- file globs: `foundations/packet/*.md` (superseded v1 packet kept verbatim — its broken link is historical), `.migration/approved-plan.md` (history), `templates/*.md` (placeholder links by design)

No curriculum, audit or migration content is excluded.

## Test results on the current (pre-migration) tree

| checker | exit | result |
|---|---|---|
| `build_topic_list.py` | 0 | PASS — 157 topics, file unchanged |
| `check_links.py` | 1 | FAIL — 1 failure / 571 links |
| `check_citations.py` | 0 | PASS — 0 failures / 0 citations (no citations exist yet; coverage of the checker itself tested below) |
| `check_status.py` | 1 | FAIL — 1 failure / 76 files |
| `check_mapping.py` | 1 | FAIL — 18 failures / 88 items |
| `check_coverage.py` | 1 | FAIL — inventory does not exist yet (expected) |

### Real issues the checkers found

1. **`00-engineering-foundations/study-packets/phase-0-foundations.md:198`** — `[topic page](git-workflow/README.md)` is broken *today*: the target lives at `00-engineering-foundations/git-workflow/README.md`, not inside `study-packets/`. Pre-existing defect, unrelated to the redesign. The packet is kept verbatim, so this stays; the fix, if wanted, is a `fix(foundations)` commit by the author.
2. **`templates/learning-topic.md:3`** — `../<NN-domain>/README.md` is a placeholder link. Excluded by design after first run (templates are not real links), documented above.
3. **`project-case-studies/PROJECT-ENGINEERING-MATRIX.md:12`** — contains a status label in a legend table. This file disappears at Task 7; the checker correctly flags the current state.
4. **Audit findings whose evidence is thinner than the format promises** (this is the important one):
   - `AGRO-12` has no classification, severity or confidence — it is a one-line "Informational" note, not a full finding.
   - `AGRO-07`, `AGRO-11` have no `Confidence:` line.
   - `RC-06` (a "nothing wrong, documented" entry) and `TS-06` (a bundle of four small items) have no classification/severity/confidence.
   - `TS-01…TS-06` are reconstructed from a lost subagent file; formal fields are partial.
   - `RC-05`'s classification cell says `Informational`, copy-pasted from its severity; the block itself still says "Potential Issue … dropped to Informational". The register row contradicts its own report.
   - The register's "Manual-verification list" repeats rows (BAPAS-02, BAPAS-09, GAWE-02, GAWE-06, TS-03) with 3 cells — those are list rows, not findings.
   - Result: `RC-05` and `RC-06` use a non-vocabulary classification; six register rows are malformed for the checker's purposes.
   
   **These must be repaired before Task 7 promotion** — Task 3's plan must include an explicit "normalise audit format" step that (a) gives every ID its classification/severity/confidence, (b) separates the manual-verification list from the register table, (c) splits TS-06 into individual items with IDs if they are kept, or records them as a single `TS-06` with one classification. No finding is dropped.

### Checker self-tests

- `check_citations`: fed a synthetic line containing `agroledger:backend/src/main.ts:20` (real, 20 lines) and agroledger backend main.ts line 999 (out of range in this example) (out of range) → first passes, second reported "line 999 > 20 lines".
- `check_status`: flagged `PROJECT-ENGINEERING-MATRIX.md` legend row and did **not** flag prose mentions such as "Never mark something Validated because it was read" in CONTRIBUTING (allowed file anyway) or the definition lists.
- `check_links`: 571 links checked; the stands-alone `git-workflow/README.md` break reported with file:line.

## Commands executed

```bash
python scripts/build_topic_list.py --root .
python scripts/check_links.py --root .
python scripts/check_citations.py --root .
python scripts/check_status.py --root .
python scripts/check_mapping.py --root .
python scripts/check_coverage.py --root .
git -C /d/agroledger show abd602b:backend/src/main.ts            # read-only
sed -n '196,200p' 00-engineering-foundations/study-packets/phase-0-foundations.md
```
