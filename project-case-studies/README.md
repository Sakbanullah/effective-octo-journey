# Project Case Studies

Engineering case studies of the software I have already built, analysed from source and connected to the learning domains of this repository. Each study separates **what the code does** from **what I understand about it** and records the second only as learning status.

These are not portfolio pages. Every finding cites a file and a symbol, and the weaknesses are part of the record.

| Project | Main engineering focus | Status |
|---|---|---|
| [AgroLedger](agroledger/README.md) | Financial workflows, transactional integrity, lock ordering, database constraints | Inspected · clean tree |
| [TryoutSim](tryoutsim/README.md) | Exam workflow state machine, frozen-snapshot scoring, database guards, API layer | Inspected · ~30 files uncommitted |
| [Raccoon Coffee](raccoon-coffee/README.md) | Authentication and revocation, CSRF, upload validation, content management | Inspected · 1 untracked file |
| [Gawe](gawe/README.md) | Python/FastAPI runtime, session-bound CSRF, SSRF guard, crash recovery, consent-gated LLM | Inspected · 1 untracked file |

Cross-project:

| Document | Purpose |
|---|---|
| [PROJECT-ENGINEERING-MATRIX.md](PROJECT-ENGINEERING-MATRIX.md) | Side-by-side comparison with evidence links |
| [ENGINEERING-KNOWLEDGE-GAPS.md](ENGINEERING-KNOWLEDGE-GAPS.md) | What is demonstrated, what needs improvement, what is missing, what needs deeper study |

## Key to every label

Taken verbatim from the source analysis and used consistently in all documents:

| Label | Meaning | Does it imply learning status? |
|---|---|---|
| **Verified implementation** | The implementation exists and was inspected; it does what it claims | No |
| **Verified weakness** | The implementation exists, and a concrete weakness was identified | No |
| **Potential vulnerability** | A security weakness that follows from the code | No |
| **Not implemented** | No implementation found in the inspected scope | No |
| **Unknown** | Insufficient evidence to decide | No |
| **Not inspected** | Outside the analysis scope | No |

Learning status (Not Started / In Progress / Revisiting / Validated) is defined in [README §8](../README.md#8-progress-tracking) and applies only to the learning progress, not to what a project implements.

## The key distinction: implemented ≠ understood

| Project | Implemented | Learning status |
|---|---|---|
| AgroLedger | Financial flows, transactions and locks (through Prisma) | **Not Started** — identified as a good source for Revisiting once study begins |
| TryoutSim | Frozen-snapshot scoring, database guards | **Not Started** |
| Raccoon Coffee | Authentication, revocation, upload validation | **Not Started** |
| Gawe | Session-bound CSRF, SSRF guard, FastAPI request model, crash recovery | **Not Started** |

A feature implemented in a project is practical evidence. It is not proof of mastery — see [ENGINEERING-KNOWLEDGE-GAPS.md](ENGINEERING-KNOWLEDGE-GAPS.md) for the distinction and why none of these topics is marked Validated.

## Method

1. Read the source, not the READMEs. Documentation claims were treated as hypotheses.
2. Cite file paths and symbols for every finding.
3. Label each finding by what was actually established.
4. Link to a learning domain and a learning topic for every finding that teaches something.
5. State the limitations of the inspection (static only, not run, uncommitted code).
6. Never modify the projects.
