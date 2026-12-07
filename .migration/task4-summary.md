# Task 4 — curriculum inventory and ten domain READMEs

Created (nothing else moved, edited or deleted):

| path | content |
|---|---|
| `curriculum/inventory.md` | 157 rows, original order and wording, stable IDs, tier, phase, objective, implementation status, evidence, page column |
| `curriculum/README.md` | ten domains, tiers, phases, written-vs-inventoried rule, evidence rule |
| `curriculum/01-database … 10-system-design/README.md` | scope, topics table, tier/phase/evidence mixes, what gets written when, dependencies, mapping note |
| `.migration/assignments.tsv` | working file: domain, topic, tier, phase per row |
| `.migration/evidence-map.tsv` | working file: topic → implementation status, evidence citations, rationale |

## Counts

**By tier:** Core 106 · Supporting 43 · Advanced 8 = 157.

**By phase:** 1 → 37 · 2 → 26 · 3 → 18 · 4 → 13 · 5 → 47 · 6 → 16 = 157.
**Core by phase:** 1 → 34 · 2 → 19 · 3 → 10 · 4 → 9 · 5 → 25 · 6 → 9 = 106.

**By domain:** Database 15 (C13/S2/A0) · Backend 14 (10/4/0) · Architecture 14 (9/3/2) · Testing 14 (11/3/0) · Security 24 (16/6/2) · DevOps 19 (10/8/1) · Reliability 17 (12/4/1) · Performance 14 (9/5/0) · Production 12 (7/5/0) · System Design 14 (9/3/2).

**By implementation status (evidence):** Implemented 29 · Needs Improvement 26 · Partially Implemented 20 · Used but Not Verified 18 · Not Found 64.

## Tier judgments worth reviewing

- **Core but Phase 2/3 rather than 1**: Transaction Isolation Levels, Locking, Race Conditions, Background Jobs, External API Integration, Error Classification. They are essential for a Senior engineer, but you meet them first under concurrency; the database/backend service can be correct without touching them deliberately. Each is marked Core, not Supporting, because they are day-to-day obligations at senior level.
- **Supporting**: architecture styles (Clean Architecture, DDD, Modular Monolith), deployment strategies, load/stress testing, most DevOps depth. Needed for judgment, not daily.
- **Advanced**: Event-Driven Architecture, Microservices Fundamentals, Multi-Tenant Architecture, Event-Driven System Design, Infrastructure/Cloud Security, Infrastructure as Code, Transaction Recovery. Each becomes relevant at a scale or environment none of my projects has.
- **Security is the most Core-dense domain (16/24)** because two of the findings are Critical and the rest of the domain is where the same code fails first.
- **`Not Found` is 64 of 157.** That is honest: no CI, no Docker, no Redis, no metrics, no backup, no broker, no deployment. Many of them are Phase 5/6 topics that will start from zero.

## Checker results

| checker | before Task 4 | after Task 4 |
|---|---|---|
| build_topic_list | PASS 157 | PASS 157 |
| check_links | FAIL 1 | FAIL 15: 12 × `progress.md`/`foundations/`/`projects/case-studies/` (targets created in Tasks 7–10), 1 pre-existing packet link, 1 in the Task 2 record (a citation example), 1 legacy matrix file that Task 7 removes |
| check_citations | FAIL 1 (own record token) | FAIL 1 (own record token) |
| check_status | FAIL 1 | FAIL 1 (same legacy matrix legend) |
| check_mapping | FAIL 18 (unchanged baseline) | FAIL 18 (unchanged baseline) |
| check_coverage | FAIL (no inventory) | **PASS — 157/157** |

Exact-order check: the inventory's topic column equals `.migration/topics-source.md` line for line (`exact order match True`); 157 unique IDs.

## Known discrepancies to resolve before Gate B

1. The three link failures after Task 4 point at destinations that do not exist yet; they must be re-run after Task 7 (`foundations/`, `projects/`) and Task 9 (`progress.md`).
2. The legacy `PROJECT-ENGINEERING-MATRIX.md` still carries a status label in its legend and a broken relative link; both are removed with the file in Task 7.
3. `curriculum/07-reliability/README.md` lists 17 topics, but the retry topic page `retry-backoff-and-jitter.md` (an existing verified document) is not one of the 157 — it will sit in that directory as a supporting note, referenced from the Retry Strategies / Exponential Backoff rows once Task 6 writes pages. It is not counted.
