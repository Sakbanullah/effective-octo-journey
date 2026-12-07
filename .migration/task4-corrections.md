# Task 4 — corrections after review

No topic names, IDs, ordering or domain mappings changed. 157 rows, 157 unique IDs, original order (machine-checked).

## 1. Changed rows — old → new

| ID | Topic | Field | Old | New | Reason |
|---|---|---|---|---|---|
| Tes-005 | Database Testing | Phase | 2 | **1** | Review. DB-backed tests in TryoutSim and Gawe; Phase 1 is where the first database-backed service is tested. |
| Per-007 | Redis | Tier | Core | **Supporting** | Review. A specific technology, not a competency. |
| Per-007 | Redis | Phase | 5 | 5 (unchanged) | Review. |
| Dat-015 | Database Backup & Recovery | Tier | Supporting | **Core** | Review. Operating a database requires restore capability. |
| Dat-015 | Database Backup & Recovery | Implementation | Not Found | **Partially Implemented** | **Evidence correction.** TryoutSim `docs/architecture/DEPLOYMENT_AND_BACKUP.md` and Raccoon Coffee `backend/deployment/BACKUP.md` ship backup/restore procedures. |
| Pro-009 | Backup Strategy | Implementation | Not Found | **Partially Implemented** | Same evidence; the distinction from Dat-015 is now explained in the Production README (DB mechanics vs operating policy). |
| Sec-001 | Cybersecurity Fundamentals | Implementation | Implemented | **Partially Implemented** | Only three of five repos have security code. |
| Sec-010 | Cross-Site Scripting (XSS) | Implementation | Used but Not Verified | **Not Found** | Index search: no XSS test/sanitizer. Frontends were not inspected — stated in Evidence. |
| Sec-017 | Secure File Upload | Implementation | Implemented | **Implemented** | Confirmed, documented as one strong and one weak implementation. |
| Sec-017 | Secure File Upload | Tier | Supporting | **Core** | Securing uploads is a routine backend obligation. |
| Dev-002 | Git Workflow & Branching | Implementation | Implemented | **Used but Not Verified** | Was based on the *learning repo's* commit history — the column describes the five repos only. |
| Dev-003 | Linux CLI for Ops | Implementation | Implemented (founded on this repo) | **Not Found** | Same error; index search of all five: no runbook/systemd/deploy script. |
| Tes-012 | Code Review | Implementation | Used but Not Verified | **Not Found** | Index search: no CODEOWNERS/PR template. |
| Sec-020 | TLS/HTTPS | Implementation | Used but Not Verified | **Partially Implemented** | Raccoon Nginx template terminates TLS via certbot. |
| Sec-021 | Dependency Vulnerability Mgmt | Implementation | Not Found | Not Found (evidence clarified) | Search scope named. |
| Sec-022 | Security Testing | Implementation | Not Found | **Partially Implemented** | Raccoon ships Nginx templates; no security test suite. |
| Bac-013 | API Documentation | Implementation | Not Found | **Partially Implemented** | Gawe `docs/phase-00/contracts/openapi.yaml` (DRAFT), Bapas `docs/07-referensi-api.md`. |
| Rel-015 | Metrics & Monitoring | Row | malformed (10 cells) | fixed, `Not Found` | Rebuilt; evidence states search scope. |
| Arc-014 | ADR | Implementation | Partially Implemented → corrected citation | `tryoutsim:docs/decisions` | Citation was `backend/docs` — wrong path. |
| Sys-002, Sys-013, Sys-014, Arc-013, Dat-004 | various | Evidence | citations to non-existent paths | corrected paths | Citations verified resolvable at pinned SHA. |

## 2. Aggregation rule (now written into `curriculum/inventory.md`)

Implementation describes the **five audited repositories only**. `Needs Improvement` outranks `Implemented`; `Not Found` requires a stated search (file index at the pinned SHA, grep, or a read of the module). Absence of inspection is never reported as absence of capability.

## 3. Citation format and checker

Canonical token: backticked `repo:path` or `repo:path:line`, repo keys from `.migration/repos.json`, verified with `git cat-file -e <sha>:<path>` semantics.

- `scripts/check_citations.py` was fixed: (a) its `repos.json` had lost its commas (invalid JSON) and was rebuilt; (b) the token regex now accepts several tokens per cell and an optional `:line`; (c) token resolution now uses the real git object check. It counts **every** citation, not examples: **201 citations checked, 0 unresolvable**.
- `scripts/check_status.py` gained one documented exemption: `curriculum/inventory.md`, which defines the five values in a legend table. This fixes a false positive, not a weakening.

## 4. Six-checker results (after corrections)

| checker | result |
|---|---|
| build_topic_list | PASS — 157, unchanged |
| check_links | FAIL 15 — all point at files Tasks 7–10 create (`progress.md`, `foundations/`, `projects/case-studies/`), one pre-existing packet link, one legacy matrix file |
| check_citations | **PASS — 201 citations, 0 failures** |
| check_status | FAIL 1 — legacy `PROJECT-ENGINEERING-MATRIX.md` legend (removed at Task 7) |
| check_mapping | FAIL 18 — unchanged Task 2 baseline (audit blocks), to be fixed by normalisation after promotion |
| check_coverage | PASS — 157/157 |

## 5. Final counts

Tier: Core **107** · Supporting **42** · Advanced **8**. Phase: 1 → 44 (39 Core) · 2 → 25 (18) · 3 → 18 (11) · 4 → 13 (9) · 5 → 41 (21) · 6 → 16 (9). Implementation: Partially 27 · Implemented 26 · Needs Improvement 26 · Not Found 63 · Used but Not Verified 15.

Security is now 17/24 Core **because of competency**, not the audit: Authentication, Authorization, Access Control, Injection, Password, File Upload, Secrets, API Security, Threat Modelling, OWASP, etc. The Critical findings are remediation priority in `audits/register.md` only.

## 6. Unresolved evidence gaps (kept separate)

- 63 `Not Found` rows. For most, the search scope is the five-repo file index at the pinned SHA; the index proves *no file*, not *no behaviour*. Rows where the behaviour could hide inside a file are labelled `Not Found` with "not inspected" where that applies (Sec-010 frontends, Dev-003 ops commands).
- TS-01…TS-06 line cites are still lost with the lost subagent file; marks `to verify` until Task 7 normalisation.
- No dependency CVE scan exists for any repo (Sec-021 remains `Not Found`; that is a gap in the audit, not a finding that they are vulnerable).
