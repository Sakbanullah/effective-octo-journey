# Task 4 — final corrections (Gate A review round 2)

157 topics, original order and wording, 157 unique IDs — unchanged. Domain READMEs regenerated with `scripts/refresh_domain_readmes.py`.

## 1. Changed rows

| ID | Topic | Field | Before → After | Reason |
|---|---|---|---|---|
| Dat-012 | Connection Pooling | status | Needs Improvement → **Partially Implemented** | No finding covers pooling; two pool models exist, neither configured. |
| Dat-012 | | objective/evidence | rewritten; finding IDs removed | No finding supports "Needs Improvement": AGRO-06 is secrets/config, not pooling. |
| Bac-005 | Business Logic Organization | status | Needs Improvement → **Partially Implemented** | No finding on layering; evidence is descriptive. |
| Bac-008 | File Upload & Processing | objective/evidence | IDs from **BAPAS-12**; duplicates removed | A stray un-numbered duplicate `bapas-oku` token removed. |
| Arc-013 | Refactoring & Technical Debt | status | Needs Improvement → **Partially Implemented** | No finding on technical debt; evidence is a documentation/debt record. |
| Arc-013 | | evidence | duplicated `bapas-oku:docs/UTANG-TEKNIS.md` removed | — |
| Rel-011 | Background Job Reliability | status | Needs Improvement → **Implemented** | No finding contradicts Gawe's lifecycle; GAWE-02 is lock lifetime, not job reliability. |
| Sec-017 | Secure File Upload | status | Implemented → **Implemented** (kept) | Strong Raccoon implementation, weak Bapas; both cited; no finding applies to Raccoon's uploader (BAPAS-12 applies to the Bapas row, Bac-008). |
| Tes-010 | Contract Testing | objective/evidence | coverage-tool text → **pact/contract search** | Wrong evidence scope was used before. |
| Tes-011 | Code Coverage | objective/evidence | CODEOWNERS text → **coverage tool search** | Same correction. |
| Tes-012 | Code Review | objective/evidence | CODEOWNERS/PR template search | Same correction (now correctly about review process). |
| Sec-022 | Security Testing | status | Partially Implemented → **Not Found**; Nginx citation removed | Deployment config is not security testing. Raccoon's suite is git-ignored, not shipped. |
| Dev-015 | Database Migration During Deployment | status | Not Found → **Partially Implemented** | Gawe runs migrations at start; TryoutSim/Raccoon document migration steps. |
| Dev-017 | Reverse Proxy | status | Not Found → **Implemented** | Raccoon ships Nginx config templates (Objective says "configuration templates"). |
| Rel-014 | Structured Logging | status | Not Found → **Partially Implemented** | Gawe has `logging.py`; the others do not. |
| Pro-002 | Application Deployment | status | Not Found → **Partially Implemented** | Raccoon ships deployment configuration; nothing is deployed (Objective says so). |
| Per-014 | Benchmarking | status | Partially Implemented (learning-repo evidence) → **Not Found** | The evidence was from *this learning repository*, not the five. `research`/`experiments` rows now cite the five-repo index. |
| Sys-006 | System Architecture Design | evidence | "—" → `gawe:backend/src/gawe/api/app.py`, `agroledger:backend/src/app.module.ts` | `Used but Not Verified` now has explicit evidence. |
| Sys-004 | Database Design | evidence | finding IDs now valid, spaced correctly | — |
| Sec-010 | XSS | status | `Not Found` → `Not Found`; objective strengthened | "absent in the audited backend scope only; **frontends not inspected**". |
| Sec-021 | Dependency Vulnerability Mgmt | status | Not Found (objective clarified) | Repo audit docs are code audits, not CVE scans. |
| All | finding IDs | format | `AGRO-1` → `AGRO-01`, normalised | 44 valid IDs used; none outside `audits/register.md`. |

**Finding-ID validation:** every `Needs Improvement` row cites at least one ID; every cited ID is one of the 44 (script-checked against `.redesign/bug-register.md`; zero invalid).

**Five status values preserved** (no invented statuses): qualifiers moved from the status word into the Objective text (Dev-017 "configuration templates", Pro-002 "deployment configuration", Dev-015 "documented migration steps").

## 2. Six-checker results

| checker | result |
|---|---|
| build_topic_list | PASS — 157, unchanged |
| check_citations | **PASS — 205 citations, 0 failures** |
| check_coverage | PASS — 157/157 |
| check_links | FAIL 15 — targets created by Tasks 7–10 (12), legacy packet link (1), legacy matrix (1), one in the Task 2 record (1) |
| check_status | FAIL 1 — legacy matrix legend (removed in Task 7) |
| check_mapping | FAIL 18 — Task 2 baseline (audit blocks, fixed by Task 7 normalisation) |

## 3. Final counts

Tier: Core 107 · Supporting 42 · Advanced 8. Phase: 1 → 44 · 2 → 25 · 3 → 18 · 4 → 13 · 5 → 41 · 6 → 16.
Implementation: Not Found 60 · Partially Implemented 29 · Implemented 27 · Needs Improvement 22 · Used but Not Verified 15. `Needs Improvement` = 22 rows, all with valid finding IDs.

## 4. Remaining evidence gaps (still unresolved)

- 60 `Not Found`: the file index proves absence of *files*, not *behaviour*, except where the topic is file-shaped (coverage tool, CI workflow, threat-model doc). Sec-010 is explicitly audited-scope-only.
- No frontend inspection for any of the five; Sec-010 carries that limitation in its Objective.
- TS-01…TS-06 line cites still lost; mark `to verify` at Task 7.
- No CVE scan (Sec-021 remains Not Found).
