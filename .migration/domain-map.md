# Domain → topic map

Source: `.migration/user-spec-verbatim.md` (the complete original request, recovered from the session transcript). Topic list: `.migration/topics-source.md` — **157 topics**, grouped into the ten domains by the verified first-topic line boundaries below.

| # | Domain (as the user named them) | First topic | Last topic | Topics |
|---|---|---|---|---|
| 1 | Database Engineering | Relational Database Fundamentals (line 49) | Database Backup & Recovery (line 63) | 15 |
| 2 | Backend Engineering | HTTP Fundamentals & Request Lifecycle (64) | Backend Application Configuration (77) | 14 |
| 3 | Software Architecture & Design | Separation of Concerns (78) | Architecture Decision Records (ADR) (91) | 14 |
| 4 | Testing & Quality Engineering | Software Testing Fundamentals (92) | Test Automation (105) | 14 |
| 5 | Cybersecurity | Cybersecurity Fundamentals (106) | Cloud Security Fundamentals (129) | 24 |
| 6 | DevOps & CI/CD | DevOps Fundamentals (130) | TLS Certificate Management (148) | 19 |
| 7 | Reliability Engineering | Reliability Fundamentals (149) | Transaction Recovery (165) | 17 |
| 8 | Performance & Scalability | Performance Fundamentals (166) | Benchmarking (179) | 14 |
| 9 | Production Engineering & Observability | Production Environment Management (180) | Production Maintenance (191) | 12 |
| 10 | System Design & Engineering Judgment | Requirement Analysis (192) | Technical Decision Making (205) | 14 |

Sum 157 = the count in `topics-source.md`. Counts are generated, never hand-derived; Task 1 Step 3 re-runs the generator and diffs this table.

**Line boundaries (first line of each domain's first topic, 1-based, in `user-spec-verbatim.md`):**
`49, 64, 78, 92, 106, 130, 149, 166, 180, 192`; the last topic is line `205`. These are what `scripts/build_topic_list.py` reads.

**Note on the user's message count:** the original request says "approximately 300 topics"; the enumerated list is 157. 157 is authoritative.
