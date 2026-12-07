# Audit normalisation specification

Status: **specification only — not executed.** Execution happens in Task 7, step immediately after the five audit reports and the register are promoted from `.redesign/` into `audits/`. Task 7 step 0 saves the originals as `audits/_originals/` before any edit.

## Why

The Task 2 checker found that the audit reports do not all honour the format the register promises (decision 3 of the approval: every finding needs ID, classification, severity, confidence, domain/topic, evidence). The gaps are recorded per finding below — measured, not guessed — and the normalisation fills them **from evidence already in the repository or the cited source, or marks them `unresolved`**.

## Rules

1. **Nothing is removed.** The original 44 IDs stay; every original line is kept; new lines are added. Where the original block is a stub (AGRO-12, RC-06, TS-06), the original text is kept verbatim as a quoted paragraph under `Original note`, and the formal fields are added around it.
2. **No invented values.**
   - Classification / severity: taken from the register row when the block lacks one; if the register row is malformed (RC-05), the block's own text prevails and the register is corrected to match.
   - Confidence: `High` only where the original block's evidence states a direct source read; `Medium` where the block itself says "static reasoning", "speculative", or "not reproduced"; if the block gives no basis at all, `unresolved — confidence not stated at audit time`.
   - Learning domain/topic: from the register's Domain/Topic columns; if blank, `unresolved — no topic assigned`.
   - Evidence: **never invented**. Taken from the block's own `Where`/`What` lines plus the commands that can verify it, marked `to verify`. Where the block was reconstructed and its file:line was lost (TS-01…TS-06), evidence is whatever the reconstruction retained, plus `line cites lost with the subagent file; re-check before relying on them`.
3. **Manual-verification items separated.** The register's "Manual-verification list" rows are moved out of the findings table into a separate block headed `## Manual verification needed (not findings)`; each row keeps its ID and the run-it instruction. The finding set stays 44.
4. **No splitting.** TS-06 stays one finding (its four bullets share one topic: reliability/config in TryoutSim). TS-01…TS-06 keep their IDs.

## Field-completeness baseline (measured at Task 2, all 44 blocks)

| finding | missing fields |
|---|---|
| AGRO-04, 05, 06, 08, 09, 10, 13 | Evidence |
| AGRO-07 | Confidence, Evidence, Fix |
| AGRO-11 | Confidence, Evidence, What |
| AGRO-12 | Classification, Severity, Learning, Confidence, Evidence, What, Where, Fix |
| BAPAS-03, 07, 08, 09, 12 | Evidence |
| BAPAS-06, 11 | Learning, Evidence, What |
| GAWE-03, 05 | Evidence |
| GAWE-04 | Learning, Evidence, Fix |
| GAWE-06 | Evidence, Fix |
| GAWE-07 | Learning, Evidence, Fix |
| RC-01, 02, 03, 05 | Evidence |
| RC-04 | Evidence, Fix |
| RC-06 | Classification, Severity, Learning, Confidence, Evidence, What, Where, Fix |
| TS-01 | Learning |
| TS-02 | Learning, Evidence |
| TS-03 | Learning, Evidence, Where, Fix |
| TS-04 | Learning, Evidence, Fix |
| TS-05 | Learning, Evidence, Where |
| TS-06 | Classification, Severity, Learning, Confidence, Evidence, What, Where, Fix |
| AGRO-01–03, BAPAS-01,02,04,05,10, GAWE-01,02 | complete |

Everyone else (18 findings) is complete. Note that many blocks carry `**Where:**` and `**Repro:**` but not a line labelled `**Evidence:**`; normalisation re-labels or adds the Evidence line from the existing Where/Repro text — it does not add new claims.

## Canonical block format after normalisation

```markdown
### <ID> — <title>
- **Classification:** <vocabulary value>        (required)
- **Severity:** <Critical|High|Medium|Low|Informational>   (required)
- **Learning:** <domain> / <topic> · <secondary topics>    (required; `unresolved` allowed)
- **Where:** `<repo>:<path>:<line>`              (required; use the citation format the
                                                 checker can resolve)
- **What:** …
- **Why it matters:** …
- **Evidence:** …                                 (required; `to verify` allowed)
- **Repro:** … / static reasoning
- **Fix:** …
- **Verify after fix:** …
- **Confidence:** <High|Medium|Low | unresolved — reason>   (required)
- **Prior audit:** … (optional)
- **Original note:** … (only for AGRO-12, RC-06, TS-06)
```

Where a `Where`/`Repro` line already exists it is kept as written; the `<repo>:path:line` form is added in the same line when a path and line are known, so check_citations can verify it.

## Per-finding actions (the work list for Task 7)

| ID | action | source of the added values |
|---|---|---|
| AGRO-04 | add Evidence | block's Where + Repro lines |
| AGRO-05 | add Evidence | block's Where line |
| AGRO-06 | add Evidence | block's Where line |
| AGRO-07 | add Confidence, Evidence, Fix | prior audit line; block text says "confirmed by prior audit" → Confidence Medium |
| AGRO-08 | add Evidence | block's Where + "zero call sites" statement |
| AGRO-09 | add Evidence | Where line |
| AGRO-10 | add Evidence | Where line |
| AGRO-11 | add Confidence, Evidence, What | block's Note (says what half is verified) |
| AGRO-12 | full stub → canonical block; original line kept as Original note | register row: Improvement Opportunity / Informational; Where `agroledger:backend/src/main.ts:20` (verified 23-line file) |
| AGRO-13 | add Evidence | Where line |
| BAPAS-03, 07, 08, 09, 12 | add Evidence | Where lines |
| BAPAS-06, 11 | add Learning, Evidence, What | register row + Where line |
| GAWE-03, 05 | add Evidence | Where lines |
| GAWE-04 | add Learning, Evidence, Fix | register row + block text |
| GAWE-06 | add Evidence, Fix | block text + register |
| GAWE-07 | add Learning, Evidence, Fix | register row + block text |
| RC-01 | add Evidence | Where line + `git ls-tree` result quoted in block |
| RC-02, 03, 05 | add Evidence | Where lines |
| RC-04 | add Evidence, Fix | Where line + block's "Improvement" paragraph |
| RC-06 | full stub → canonical block, classified **Informational / not a finding**, kept in place so the ID is not lost; original line kept as Original note | block text |
| TS-01 | add Learning | register row |
| TS-02 | add Learning, Evidence | register row; evidence = "reconstructed from subagent hand-back; line cites lost" |
| TS-03, 04, 05 | add Learning, Evidence, Where/Fix | register row; `where` marked `unresolved — line cites lost with the subagent file` |
| TS-06 | add all missing fields; **not split**; four bullets kept; classification from register (`Potential Issue`), severity per bullet `Low`, confidence `Low` (agent said some speculative) | register + block |

**Register corrections**: RC-05's classification cell `Informational` → `Potential Issue` (block text). RC-06 classification `Informational` is correct (it is not a defect). Manual-verification rows moved out of the findings table.

## Reconciliation (to be run in Task 7 and reported here)

```
original register rows (findings): 44
final register rows (findings):    expected 44
IDs preserved:                     expected 44
IDs split:                         expected 0
IDs merged:                        expected 0
IDs added:                         expected 0 (RC-06 already existed)
manual-verification items moved:   5 rows → separate block
```

The result section of this file will be filled with actual numbers produced by `scripts/check_mapping.py` and a row-by-row diff (`sha256` of each ID's block before and after, plus a field-count delta), not with the expectation above.
