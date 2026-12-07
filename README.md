# effective-octo-journey — Backend Engineering Learning System

> A ten-domain curriculum for becoming a Senior Backend Engineer, built from verified evidence in five real repositories.

## What this is

166 topics across ten domains, three tiers and six learning phases, each with a page that teaches the concept, shows how it fails in code I actually wrote, and sets an exercise. The five projects are read-only evidence; the learning progress is mine alone.

## Read this first (five minutes)

1. [`curriculum/README.md`](curriculum/README.md) — the ten domains, tiers, phases, how pages work.
2. [`curriculum/inventory.md`](curriculum/inventory.md) — all 166 topics with ID, tier, phase, objective, and what my code does.
3. [`progress.md`](progress.md) — the only place status lives. Implementation is what the code does; **Understanding is mine and starts at `Not Studied`.**
4. [`ROADMAP.md`](ROADMAP.md) — the six phases and their exit criteria.

## Map

| Path | What lives there |
|---|---|
| [`curriculum/`](curriculum/README.md) | The ten domain READMEs, the inventory, and every topic page (`NN-domain/<topic-slug>.md`) |
| [`foundations/`](foundations/README.md) | Phase 0: 11 worked topics (Linux, shell, Git, debugging, errors, config, environment, docs, problem solving) with answer key and a runnable Git self-check |
| [`projects/`](projects/README.md) | Five case studies + the cross-project experience matrix |
| [`audits/`](audits/README.md) | 44 findings across the five repositories: register, per-repo reports, lessons learned |
| [`evidence/`](evidence/README.md) | Experiments and benchmarks with recorded results |
| [`templates/`](templates/learning-topic.md) | The per-topic page template |
| [`references/`](references/README.md) | Cross-cutting research (e.g. language selection) |
| [`scripts/`](scripts/) | The six checkers that keep the repository honest |

## The five reference repositories (read-only)

| Repo | Pinned commit | Why it is evidence |
|---|---|---|
| AgroLedger | `abd602b` | NestJS + Prisma + MariaDB financial workflow; lock ordering, settlement transactions |
| TryoutSim | `c304fce` | Hand-written HTTP server + Prisma/PostgreSQL exam lifecycle; DB guards, snapshot scoring |
| Raccoon Coffee | `fd61b11` | NestJS + MySQL admin CMS; JWT revocation, CSRF, upload validation |
| Gawe | `247b380` | Python/FastAPI + PyMySQL job application tool; SSRF guard, task recovery, retry jitter |
| Bapas OKU Connect | `25b2be4` | Express + MySQL handover system; RBAC, JWT, migrations |

They are **never modified** by this repository. Every citation is a `repo:path` token verified against the pinned commit by `scripts/check_citations.py`.

## How to study

- Read the topic page; run its examples.
- Do the exercises in the page's *Exercises* section, and nothing in a reference repository.
- Write the explanation in the page's *Evidence* section and only then move your status in `progress.md`.
- Statuses: `Not Studied` → `Studying` → `Needs Reinforcement` → `Understood` → `Demonstrated`.

## House rules

- Implementation evidence is not understanding. `Implemented` in `progress.md` says nothing about what I know.
- Nothing is marked `Understood` or `Demonstrated` by an agent.
- Reference repositories are read-only. Experiments that need a change use an isolated copy.
- No fabricated benchmarks, results, or progress.

## Verify the repository

```bash
python scripts/build_topic_list.py --root .   # 166 topics, spec + approved additions
python scripts/check_coverage.py  --root .    # every topic in the inventory
python scripts/check_links.py     --root .    # internal links
python scripts/check_citations.py --root .    # repo:path citations at pinned SHAs
python scripts/check_status.py    --root .    # status only in progress.md
python scripts/check_mapping.py   --root .    # 44 finding IDs, register <-> reports
```
