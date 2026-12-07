# REDESIGN PLAN — Backend Engineering Learning System

Status: **awaiting approval.** Nothing in the existing repository is moved, rewritten or deleted until this plan is approved. All evidence it rests on is already on disk in `.redesign/` (`audit-*.md`, `bug-register.md`, `experience-matrix.md`; the folder is git-ignored by default — see §10).

---

## 1. What the audit found in the current repository

Inspected: all 69 Markdown files, the 60+ script/PDF artefacts, `git log` (17 commits, 2026-09 → 2026-12), `ROADMAP.md`, `README.md` (353 lines), the 15 domain READMEs, the 4 project case-study folders, the 2 experiments, the 13-topic Phase 0 curriculum, `templates/`, `references/`.

**Contradictions (the clear failures)**

| # | Where | What is wrong | Evidence |
|---|---|---|---|
| A1 | `README.md` §8 | Defines four progress statuses: Not Started / In Progress / Revisiting / Validated | Not the five/two-axis scheme `AGENTS.md` §7 mandates (Implemented… / Not Studied…Demonstrated) and not the ten statuses you specified |
| A2 | `README.md` §8, `ROADMAP.md` | Domain status tables carrying their own "In Progress" text, plus 15 domain README checklists, plus `ENGINEERING-KNOWLEDGE-GAPS.md` §A — **three** progress sources | grep of "Status\|Validated\|In Progress" across `0*/README.md`, `project-case-studies/*`, `README.md` |
| A3 | `project-case-studies/PROJECT-ENGINEERING-MATRIX.md` | Says "four inspected projects", no Bapas column; claims Gawe retry is "linear, no jitter" (**refuted** — full jitter in `backoff.py`); TryoutSim counts stale | `.redesign/audit-gawe.md` prior-claims check |
| A4 | `project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md:40` | Lists AgroLedger SSRF guard as demonstrated with DNS pinning — the pinning is real, the **classifier is incomplete** (AGRO-03). | `.redesign/audit-agroledger.md` |
| A5 | `README.md` §8 says "Bapas" nowhere; `AGENTS.md` lists five reference projects, the learning system names four | Fifth project absent from all evidence material |
| A6 | `00-engineering-foundations/curriculum/README.md` says it *supersedes* the 49 KB study packet; the packet is kept "untouched as the reference"; the 13 topic docs each re-state "curriculum redesign of v1 topic N" | 3,600 lines of Phase 0 for one domain, half of it duplicate path through the same 11 topics |

**Curricula facts (not failures, but decision-relevant)**

| # | Where | What | Evidence |
|---|---|---|---|
| C1 | `ROADMAP.md` + 15 domain dirs | Domain taxonomy is 15 directories (00–14) that does **not** match the ten domains you specified. Mapping exists but is implicit: e.g. your *Database Engineering* → 04; *HTTP Fundamentals / REST* → 02+03; *SOLID / DDD / monolith / ADR* → 09; *Redis / cache* → 05(+01); *Messaging* → 07; *Concurrency* → 06+10; *Testing* → 12; *Security* → 08; *DevOps* → 14; *Reliability* → 11; *Performance/Observability/Production* → 13; *System Design* → 10 | Directory listing |
| C2 | topics you listed | ~300 topics; no file in the repo currently enumerates them. The 15 domain READMEs hold partial checklists (≈140 rows total, counted). | `wc -l 0*/README.md` |
| C3 | repository | Only 1 domain has real material (00, in progress). Domains 01–14 are README checklists only. The gap between structure and content is large | `find` of domain dirs |
| C4 | preserved assets | Genuinely good, verified work: 13 Phase 0 topic docs, `phase-0-answers.md`, `git-workflow/` + `tests/selfcheck.py`, `11-reliability-engineering/retry-backoff-and-jitter.md`, `experiments/retry-backoff-jitter/` (measured 500→139), `experiments/retry-contract-mismatch-agroledger/`, `references/programming-language-selection.md`, `templates/` | read |
| C5 | structure quality | Domain READMEs are checklists, not learning material — AGENTS.md §11 forbids empty placeholder docs; a checklist-only README is close to one | read |

**Bug audit artefacts**: 5 reports, 44 findings (`.redesign/bug-register.md`).

---

## 2. The proposed architecture

Keep the knowledge you have. Replace the **tree, the lifecycle, and every status file**.

```
effective-octo-journey/
├── README.md                  entry point: what this is, how to use it in 5 minutes, where everything lives
├── ROADMAP.md                 phases, dependencies, exit criteria, current focus (one status block)
├── CONTRIBUTING.md            unchanged contract (+ status table and link rules)
├── AGENTS.md                  updated: new layout, single progress file, audit folder
│
├── curriculum/                THE CONTENT
│   ├── README.md              the ten domains, the topic inventory, learning-order, and the status table index
│   ├── 01-database/           README.md (domain map, why, order) + <topic>.md per topic
│   ├── 02-backend/
│   ├── 03-architecture/
│   ├── 04-testing/
│   ├── 05-security/
│   ├── 06-devops/
│   ├── 07-reliability/
│   ├── 08-performance/
│   ├── 09-production/
│   └── 10-system-design/
│
├── foundations/               Phase 0 — moved wholesale, not rewritten here
│   ├── README.md              index of the 11 topics, the working order, what is done
│   ├── curriculum/            the 13 topic docs + answer key (unchanged)
│   ├── packet/                the v1 packet (kept, labelled superseded)
│   ├── git-workflow/          + tests/selfcheck.py (unchanged)
│   └── build_pdf.py, build_all.py
│
├── projects/                  THE EVIDENCE
│   ├── README.md              experience matrix (from .redesign/experience-matrix.md)
│   ├── case-studies/
│   │   ├── agroledger.md  tryoutsim.md  raccoon-coffee.md  gawe.md  bapas-oku.md
│   │   └── (one page per project — "what it does, what it proves, what to learn from it")
│   └── reference-repos.md     pinned SHAs, read-only rule, how to inspect
│
├── audits/                    THE BUG FINDINGS (new)
│   ├── README.md              how to read an audit, classification/severity/confidence definitions
│   ├── register.md            the one consolidated register (.redesign/bug-register.md)
│   ├── agroledger.md  tryoutsim.md  raccoon-coffee.md  gawe.md  bapas-oku.md
│   └── lessons/               one page per cross-project pattern (5 pages, from §6)
│
├── evidence/                  THE RECORDS
│   ├── experiments/           moved: retry-backoff-jitter, retry-contract-mismatch-agroledger
│   ├── benchmarks/
│   └── notes/
│
├── templates/                 learning-topic.md (rewritten for the new topic format), experiment, benchmark, ADR
└── references/                programming-language-selection.md, curated external sources
```

**Deleted**: the 15 `NN-domain/` directories, `00-engineering-foundations/study-packets/` PDF, all `__pycache__/`, the committed Phase 0 PDFs (already git-ignored), `project-case-studies/` (content rewritten into `projects/case-studies/`), `ENGINEERING-KNOWLEDGE-GAPS.md` (merged into the single progress file), `PROJECT-ENGINEERING-MATRIX.md` (replaced by `projects/README.md`), `templates/engineering-project.md` and `templates/research-notes.md` if unused after migration (decide during migration; list open here).

**Not touched**: `README.md` written anew; `ROADMAP.md` rewritten; `AGENTS.md`, `CONTRIBUTING.md` edited (not rewritten) so the contracts stay recognisably yours.

---

## 3. Single progress file (replaces A1, A2)

**`progress.md`** at the repository root — one file, one table, two columns per topic.

```
| Topic | Implementation status | Understanding status | Evidence |
```

- **Implementation** (what the code does — from the five repos, from the audits): `Implemented` · `Partially Implemented` · `Used but Not Verified` · `Not Found` · `Needs Improvement`
- **Understanding** (yours — yours only): `Not Studied` · `Studying` · `Needs Reinforcement` · `Understood` · `Demonstrated`

Rules written into `progress.md` itself:
1. The Implementation column is filled **once**, from `.redesign/experience-matrix.md`, and cites a finding ID or case-study anchor. An agent may update it; an agent never writes `Understood` or `Demonstrated`.
2. `Understood` / `Demonstrated` require a written explanation and a recorded demonstration in the topic page's *Evidence* section — same bar the Phase 0 curriculum uses for `Validated` today, renamed to your vocabulary.
3. One file, one table, ~300 rows (topic count). No per-domain status files. No status inside `ROADMAP.md` beyond "current focus". No status in domain READMEs.

`README.md` §progress becomes a 3-line pointer to it.

---

## 4. Topic page format that scales (replaces C3, and the "large template" risk)

Your ten questions become the topic document's **fixed spine** but not ten headings; each is answered where it reads naturally:

```markdown
# <Topic>
> Domain · Tier (Core / Deep dive / Optional) · Depends on · Feeds into
## What it is (Q1)
## Why a backend engineer needs it (Q2) — the problem it solves (Q3)
## How it works (Q4) — mechanism, diagram if it earns it
## Trade-offs (Q5)
## Failure modes and mistakes (Q6)
## Connections (Q7)
## In my repositories (Q8) — concrete `file:line` at the pinned SHA, and finding IDs from audits/
## Activities (Q9) — 1–3 items: reproduce a finding in isolation / implement a missing safeguard / design a variation
## You understand this when… (Q10) — checkpoints + the one test that proves the fix
```

**Length policy**: a topic gets the shortest document that covers its content. Topics with no project evidence and no tricky mechanism (e.g. *Domain & DNS fundamentals* at Core tier) may be **one page of 80 lines**; *Transaction isolation levels* gets a long page and a reproduce-it experiment. The curriculum README states this, so no topic is padded to fill a template.

**Tiering** is what lets ~300 topics stay learnable: every topic in the inventory gets a row in `curriculum/README.md` with `Core` / `Deep dive` / `Optional` and a one-line objective, **at planning time**. Only Core topics in the current phase are written as documents. Unwritten topics are *inventoried, not stubbed* — the inventory is the single source of truth for "what remains".

*(Check at approval: this is the one decision that trades against your "all original topics must be accounted for". Accounting by inventory row ≠ written document. My recommendation is inventory-first because writing 300 documents before one is read produces a documentation project, which AGENTS.md §2 explicitly forbids.)*

---

## 5. How the bug audit becomes learning material

No bug gets its own article (your constraint). Each finding lands in **at most two** places:

1. **`audits/<repo>.md`** — the finding, verbatim from `.redesign/`, plus a "what this teaches" line and a link to its topic.
2. **The topic page's *In my repositories* + *Activities*** — e.g. `curriculum/01-database/transactions.md` links **TS-01** with the exercise "reproduce the submit race in an isolated copy, prove it with one test, fix it in the copy."

And **five cross-project lesson pages** in `audits/lessons/` — these are the only new prose articles the audit adds:
- *One rule, one layer* (AGRO-01, BAPAS-08, RC-02)
- *The guard that is never called* (AGRO-08, RC-01)
- *The safety net that isn't shipped* (RC-01, AGRO-10, BAPAS-11)
- *Secrets that assume the environment behaves* (BAPAS-01, BAPAS-02, AGRO-06)
- *The lock that outlives its connection* (AGRO-08, GAWE-02, TS-01)

---

## 6. Curriculum progression (replaces the 15-domain ROADMAP)

Ten domains, ordered by *what you need to build the next thing*, preserving ROADMAP's good principle ("architecture after systems have been built and failed"):

| Phase | Goal | Domains | Exit criteria |
|---|---|---|---|
| 0 | Foundations | `foundations/` (already built) | unchanged — existing Phase 0 exit criteria |
| 1 | One request, one row, correctly | 01 Database (schema, SQL, constraints) · 02 Backend (HTTP, validation, errors, authN) · 04 Testing (unit/integration alongside) | a tested CRUD service with a real DB, constraints enforced in DB |
| 2 | Correct under concurrency | 01 (transactions, isolation, locking) · 07 Reliability (timeouts, retries, idempotency) · 04 (DB-backed concurrency tests) | reproduce TS-01-class race in isolation and fix it with a test |
| 3 | Safe under an attacker | 05 Security (all, drilled on your own findings) | a threat model for one of your repos + two findings fixed in copy |
| 4 | Architecture with evidence | 03 Architecture (SOLID, layers, monoliths, DDD, ADR) | an ADR written for a real decision in one of your repos |
| 5 | Operate it | 06 DevOps · 09 Production · 08 Performance | CI running the tests, health checks, structured logs, one measured bottleneck |
| 6 | Design judgment | 10 System design (capacity, trade-offs, failure analysis) | a design doc reviewed against a failure scenario |

Same shape as today's ROADMAP (phases as dependency gates, not deadlines). The ordering change vs today: **Testing moves into Phase 1** (today it is split across Phase 1 and 2), and **Security moves after concurrency** (today it is a Phase 1 domain alongside networking) because your findings show the concurrency bugs are the ones you already ship, and the security ones are better learned with PG-class tools already in hand. *(Check at approval — this is a pedagogical call.)*

---

## 7. Migration — what happens to each existing file

| Existing | Action | Destination |
|---|---|---|
| `README.md` | **rewritten** | `/README.md` |
| `ROADMAP.md` | **rewritten** | `/ROADMAP.md` |
| `AGENTS.md` | **edited** (layout + progress rules) | `/AGENTS.md` |
| `CONTRIBUTING.md` | **edited** (status names) | `/CONTRIBUTING.md` |
| `00-engineering-foundations/curriculum/topic-01…11.md`, `phase-0-answers.md`, `README.md`, `build_all.py` | **moved**, topic README edited to drop "supersedes" language | `foundations/curriculum/` |
| `00-engineering-foundations/study-packets/phase-0-foundations.md` | **moved**, labelled "v1 reference — superseded" | `foundations/packet/` |
| `study-packets/*.pdf`, `curriculum/pdf/*` | **deleted** (git-ignored already, regenerable) | — |
| `00-engineering-foundations/git-workflow/` (+`tests/`, `__pycache__` deleted) | **moved** | `foundations/git-workflow/` |
| `00-engineering-foundations/README.md` | **rewritten** as the foundations index | `foundations/README.md` |
| `01…14-*/README.md` | **rewritten** into `curriculum/01…10/README.md` (domain map + inventory rows for its topics); original checklists merged into the inventory, not kept | `curriculum/` |
| `11-reliability-engineering/retry-backoff-and-jitter.md` | **moved + kept** (verified, measured) | `curriculum/07-reliability/retry-backoff-and-jitter.md` |
| `experiments/*/` | **moved unchanged** | `evidence/experiments/` |
| `benchmarks/`, `notes/`, `projects/` READMEs | **moved/merged** | `evidence/` |
| `project-case-studies/{agroledger,tryoutsim,raccoon-coffee,gawe}/*.md` (18 files) | **merged** → one page per project | `projects/case-studies/<repo>.md` |
| `project-case-studies/PROJECT-ENGINEERING-MATRIX.md` | **replaced** | `projects/README.md` |
| `project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md` | **merged** | `progress.md` (Implementation column) |
| `project-case-studies/README.md` | merged | `projects/README.md` |
| `templates/learning-topic.md` | **rewritten** for §4 format | `templates/` |
| `templates/technical-experiment.md`, `benchmark-report.md` | **kept** | `templates/` |
| `templates/engineering-project.md`, `research-notes.md` | **kept if referenced; else deleted** (decide during migration) | — |
| `references/` | **kept** | `references/` |
| `LICENSE` | untouched | — |
| `.redesign/` | **promoted**: audits → `audits/`, register → `audits/register.md`, matrix → `projects/README.md`; folder deleted after | `audits/` |

Nothing is deleted before it is read and its unique content moved (AGENTS.md §12 rule). Git history keeps everything else.

---

## 8. Content plan for the ten domains (this is what "writing" means)

I will **not** write 300 documents. Deliverable for this redesign:

1. `curriculum/README.md` — the full inventory: ~300 rows, each `topic · domain · tier · phase · prerequisite · one-line objective · repo evidence (finding id / case-study anchor or "none")`.
2. Ten domain READMEs — why the domain exists in a backend engineer's career, its topic order, its connections to other domains.
3. **Phase 0/1 Core topics written as full documents** (≈ 18–22 pages): the database, backend and testing Core topics — because those are where your findings live and where you are working now.
4. Topics that carry a specific finding get *stub-free short pages* only if they are in Phase 0/1; everything else exists as an inventory row.

If you want the whole inventory written as full pages in this pass, say so and I will say plainly what that costs (it is a multi-day job and the result is mostly unread before Phase 2).

---

## 9. Quality gates (run before I report done)

- [ ] Every one of your ~300 topics appears in `curriculum/README.md` (scripted check against a verbatim copy of your list).
- [ ] Ten domains present; each has a README.
- [ ] `progress.md` is the only file containing status labels (`grep -rE 'Understood|Demonstrated|Implemented|Not Found|Needs Improvement'` returns only `progress.md`, the audits' legend, and CONTRIBUTING's definition).
- [ ] No status labels in `ROADMAP.md`, domain READMEs, case studies.
- [ ] Every internal Markdown link resolves (scripted).
- [ ] Every `file:line` in case studies and audits resolves at the pinned SHA (scripted: `git -C <repo> show <sha>:<path>` + line count ≥ cited line).
- [ ] Every finding in `audits/register.md` has a matching block in its repo file (scripted set diff both ways).
- [ ] No secret values anywhere (the `backend/.env` blob from BAPAS-02 is referenced by path only; a grep for `@aws\|password=\|SECRET=` in new files).
- [ ] No `__pycache__`, no committed PDFs, no empty docs.
- [ ] `README.md` gets a reader from "what is this" to "do this today" in one screen.

## 10. Git / safety constraints

- Redesign happens in this repo only. Five reference repos are read-only (verified: nothing under them was modified during the audit — `git status` of each was captured before).
- I will not commit or push. You commit.
- `.redesign/` is currently untracked; I will keep it until migration, then delete it after its content is promoted.
- The destructive step is the deletion of the 15 domain directories and `project-case-studies/`. It happens **after** the move, in one commit-able state, and `git log` retains everything.

---

## 11. What I will NOT do
- Invent "understanding" evidence for you.
- Write `Validated`/`Demonstrated` anywhere.
- Add exercises' solutions outside `foundations/curriculum/phase-0-answers.md`.
- Create a topic page just to have a non-empty directory.
- Claim any finding is exploit-proof, or any repo is bug-free, beyond what §1 and the audits state.

---

## 12. Open decisions for you

1. **Inventory-first vs write-everything** (§4, §8) — recommend inventory-first for this pass.
2. **Phase order**: Security after concurrency (§6) — recommend yes.
3. **`AGENTS.md` / `CONTRIBUTING.md`** edited in place (recommended) or rewritten?
4. **Keep `study-packets/phase-0-foundations.md` (49 KB v1 packet)** as a moved reference, or delete it now that the 13-topic curriculum supersedes it? — recommend keep, one-line note.

After approval: `superpowers:writing-plans` turns this into the executable task list.
