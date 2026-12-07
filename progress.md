# Learning progress

> **The only place topic status lives.** Every other document links here.
> Two independent axes. They answer different questions and must never be read as one.

## Current focus

**Phase 1 — Database Engineering:** start with `Dat-001` (Relational Database Fundamentals) and work through the Phase 1 Core pages in inventory order. Nothing has been studied yet; that is deliberate.

## How to use this file

1. **Implementation** — what the five audited repositories do for the topic. It is evidence of *work*, not of understanding. An agent may update this column, citing a finding ID or a `repo:path`.
2. **Understanding** — yours alone. It starts at `Not Studied`. You move it:
   - `Studying` — you are working through the page;
   - `Needs Reinforcement` — you can use it but get the mechanism or trade-off wrong;
   - `Understood` — you can explain it, apply it, name the failure modes, and say when it does not apply;
   - `Demonstrated` — you wrote the evidence in the topic page's *Evidence* section and someone (or you, six months later) can check it.
3. An agent must never write `Studying`, `Needs Reinforcement`, `Understood` or `Demonstrated` for you.
4. Implementation values: `Implemented`, `Partially Implemented`, `Used but Not Verified`, `Not Found`, `Needs Improvement` (definitions in `curriculum/inventory.md`).

## Status table — all 166 topics


| ID | Topic | Domain | Phase | Implementation | Evidence | Understanding |
|---|---|---|---|---|---|---|
| Dat-001 | Relational Database Fundamentals | Database Engineering | 1 | Implemented | `agroledger:backend/prisma/schema.prisma` `tryoutsim:backend/prisma` `raccoon-coffee:backend/prisma/schema.prisma` `gawe:backend/src/gawe/db/migrations` `bapas-oku:backend/sql/bapasoku.sql` — | Not Studied |
| Dat-002 | Database Schema Design | Database Engineering | 1 | Needs Improvement | `agroledger:backend/prisma/schema.prisma` `bapas-oku:backend/model/klienModel.js` `raccoon-coffee:backend/prisma/schema.prisma` — (AGRO-01 free-string status);  (BAPAS-08 enum drift);  (RC-02 blind status) | Not Studied |
| Dat-003 | Database Normalization & Denormalization | Database Engineering | 1 | Used but Not Verified | `agroledger:backend/prisma/schema.prisma` `tryoutsim:backend/prisma` — (Sale snapshot fields ownershipType, commissionRatePerKg);  (SessionSnapshot) | Not Studied |
| Dat-004 | SQL Fundamentals & Advanced Queries | Database Engineering | 1 | Implemented | `agroledger:backend/src/settlements` `tryoutsim:backend/src/repositories` `gawe:backend/src/gawe/db/repo.py` | Not Studied |
| Dat-005 | Indexing & Execution Plans | Database Engineering | 1 | Partially Implemented | `agroledger:backend/prisma/schema.prisma` `raccoon-coffee:backend/prisma/migrations` `tryoutsim:backend/prisma` — (@@index, @@unique);  (photo index) | Not Studied |
| Dat-006 | Query Optimization | Database Engineering | 1 | Used but Not Verified | `agroledger:backend/src/money-transactions/money-transactions.service.ts` `tryoutsim:backend/src/routes` `gawe:backend/src/gawe/services` — (AGRO-09 JS over fetch-all);  (TS-04 unpaginated);  (GAWE pipline) | Not Studied |
| Dat-007 | ACID & Transaction Management | Database Engineering | 1 | Needs Improvement | tryoutsim:backend/src/repositories/session.js (TS-01); agroledger:backend/src/settlements/settlements.service.ts; raccoon-coffee:backend/src/photos/photos.service.ts; gawe:backend/src/gawe/services/tasks.py (GAWE-02); bapas-oku:backend/route/registrasiKlienRoute.js `/terima` | Not Studied |
| Dat-008 | Transaction Isolation Levels | Database Engineering | 2 | Used but Not Verified | `agroledger:backend/src/settlements/settlements.service.ts` `tryoutsim:backend/src/repositories/session.js` `raccoon-coffee:backend/src/photos/photos.service.ts` — | Not Studied |
| Dat-009 | Locking & Concurrency Control | Database Engineering | 2 | Partially Implemented | agroledger:backend/src/common/lock-order.ts (AGRO-08); agroledger:backend/src/settlements/settlements.service.ts (`FOR UPDATE`); tryoutsim:backend/src/repositories (`pg_advisory_lock`); gawe:backend/src/gawe/services/tasks.py (GAWE-02) | Not Studied |
| Dat-010 | Race Conditions & Deadlocks | Database Engineering | 2 | Needs Improvement | `agroledger:backend/src/money-transactions/money-transactions.service.ts` `tryoutsim:backend/src/repositories/session.js` `agroledger:backend/src/common/lock-order.ts` — (AGRO-02);  (TS-01);  (AGRO-08) | Not Studied |
| Dat-011 | Data Integrity & Constraints | Database Engineering | 1 | Needs Improvement | `tryoutsim:backend/prisma` `agroledger:backend/prisma/schema.prisma` `bapas-oku:backend/model` — (CHECK + triggers);  (AGRO-01/AGRO-02);  (BAPAS-08, BAPAS-09) | Not Studied |
| Dat-012 | Connection Pooling | Database Engineering | 1 | Partially Implemented | `agroledger:backend/src/prisma/prisma.service.ts` `gawe:backend/src/gawe/db/repo.py` | Not Studied |
| Dat-013 | Database Migrations | Database Engineering | 1 | Implemented | `agroledger:backend/prisma/migrations` `tryoutsim:backend/prisma/migrations` `raccoon-coffee:backend/prisma/migrations` `gawe:backend/src/gawe/db/migrations` `bapas-oku:backend/model/registrasiKlienModel.js` — (11);  (5);  (5);  (20);  (BAPAS-09) | Not Studied |
| Dat-014 | Pagination Strategies | Database Engineering | 1 | Partially Implemented | `tryoutsim:backend/src/routes` `gawe:backend/src/gawe/api/routes` `raccoon-coffee:backend/src/common/pagination-query.dto.ts` — (TS-04);  (cursor) | Not Studied |
| Dat-015 | Database Backup & Recovery | Database Engineering | 5 | Partially Implemented | `tryoutsim:docs/architecture/DEPLOYMENT_AND_BACKUP.md` `raccoon-coffee:backend/deployment/BACKUP.md` — | Not Studied |
| Bac-001 | HTTP Fundamentals & Request Lifecycle | Backend Engineering | 1 | Implemented | `tryoutsim:backend/src/http/server.js` `agroledger:backend/src/main.ts` `gawe:backend/src/gawe/api/app.py` `raccoon-coffee:backend/src/main.ts` — | Not Studied |
| Bac-002 | REST API Design | Backend Engineering | 1 | Implemented | `agroledger:backend/src/*/*.controller.ts` `tryoutsim:backend/src/routes` `raccoon-coffee:backend/src/*/**.controller.ts` `gawe:backend/src/gawe/api/routes` `bapas-oku:backend/route` — | Not Studied |
| Bac-003 | API Validation & Error Handling | Backend Engineering | 1 | Needs Improvement | `agroledger:backend/src/sales/dto/create-sale.dto.ts` `tryoutsim:backend/src/routes/index.js` `gawe:backend/src/gawe/api/errors.py` `bapas-oku:backend/route` — (AGRO-01);    (BAPAS-05-ish raw err.message) | Not Studied |
| Bac-004 | Middleware & Interceptors | Backend Engineering | 1 | Implemented | `agroledger:backend/src/main.ts` `raccoon-coffee:backend/src/uploads/upload.config.ts` `gawe:backend/src/gawe/api/app.py` `bapas-oku:backend/middleware/authMiddleware.js` — (ValidationPipe);  (interceptors);  (CSRF middleware) | Not Studied |
| Bac-005 | Business Logic Organization | Backend Engineering | 1 | Partially Implemented | `gawe:backend/src/gawe/services` `tryoutsim:backend/src/routes/index.js` | Not Studied |
| Bac-006 | Authentication & Authorization | Backend Engineering | 1 | Needs Improvement | `bapas-oku:backend/middleware/authMiddleware.js` `raccoon-coffee:backend/src/auth/jwt-auth.guard.ts` `gawe:backend/src/gawe/security` — (BAPAS-01/04/07);   (session); agroledger (AGRO-05 none); tryoutsim (none, deliberate) | Not Studied |
| Bac-007 | Session & Token Management | Backend Engineering | 1 | Needs Improvement | `bapas-oku:backend/model/userModel.js` `raccoon-coffee:backend/src/auth/auth.service.ts` `gawe:backend/src/gawe/api/routes/session.py` — (BAPAS-03);  (tokenVersion);  (GAWE-01) | Not Studied |
| Bac-008 | File Upload & Processing | Backend Engineering | 1 | Needs Improvement | `raccoon-coffee:backend/src/uploads/upload.config.ts` `bapas-oku:backend/route/wajibLaporRoute.js` BAPAS-12 | Not Studied |
| Bac-009 | Background Jobs | Backend Engineering | 2 | Implemented | `gawe:backend/src/gawe/services/tasks.py` `tryoutsim:backend/src` — (generation jobs) | Not Studied |
| Bac-010 | External API Integration | Backend Engineering | 2 | Implemented | `agroledger:backend/src/llm/infrastructure/guarded-transport.ts` `gawe:backend/src/gawe/llm/providers/openai_compatible.py` `gawe:backend/src/gawe/jobs/sources` — | Not Studied |
| Bac-011 | Webhooks | Backend Engineering | 2 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Bac-012 | API Versioning | Backend Engineering | 1 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Bac-013 | API Documentation | Backend Engineering | 1 | Partially Implemented | `gawe:docs/phase-00/contracts/openapi.yaml` `bapas-oku:docs/07-referensi-api.md` — | Not Studied |
| Bac-014 | Backend Application Configuration | Backend Engineering | 1 | Needs Improvement | `agroledger:backend/src/prisma/prisma.service.ts` `gawe:backend/src/gawe/config.py` `raccoon-coffee:backend/src/config/config.validation.ts` — (AGRO-06);   tryoutsim (TS-06) | Not Studied |
| Arc-001 | Separation of Concerns | Software Architecture & Design | 4 | Partially Implemented | `gawe:backend/src/gawe` `agroledger:backend/src/*/*.service.ts` — (layers api/services/db/security/llm) | Not Studied |
| Arc-002 | SOLID Principles | Software Architecture & Design | 4 | Used but Not Verified | `agroledger:backend/src/llm` `gawe:backend/src/gawe/llm/providers/base.py` — (hexagonal ports/adapters);  (Protocol) | Not Studied |
| Arc-003 | Dependency Injection | Software Architecture & Design | 4 | Implemented | `agroledger:backend/src/*/*.module.ts` `raccoon-coffee:backend/src/*/*.module.ts` `gawe:backend/src/gawe/llm/client.py` — (Nest DI);  (injected rng/sleep) | Not Studied |
| Arc-004 | Layered Architecture | Software Architecture & Design | 4 | Partially Implemented | `gawe:backend/src/gawe` `tryoutsim:backend/src` — (api/services/db);  (http/repositories/domain) | Not Studied |
| Arc-005 | Modular Architecture | Software Architecture & Design | 4 | Partially Implemented | `raccoon-coffee:backend/src/*/*.module.ts` `agroledger:backend/src/*/*.module.ts` — | Not Studied |
| Arc-006 | Clean Architecture | Software Architecture & Design | 4 | Used but Not Verified | `agroledger:backend/src/llm` `gawe:backend/src/gawe/llm` — (hexagonal ports/adapters);  (ports) | Not Studied |
| Arc-007 | Domain Modeling | Software Architecture & Design | 4 | Needs Improvement | `agroledger:backend/src/sales/sale-status.ts` `tryoutsim:backend/src/domain` `raccoon-coffee:backend/src/photos/photos.service.ts` — (RC-02) | Not Studied |
| Arc-008 | Domain-Driven Design Fundamentals | Software Architecture & Design | 4 | Used but Not Verified | `agroledger:backend/src/sales` — tryoutsim (domain modules);  (sale-status helpers) | Not Studied |
| Arc-009 | Design Patterns | Software Architecture & Design | 4 | Used but Not Verified | `agroledger:backend/src/llm` `gawe:backend/src/gawe/llm/providers` — (ports/adapters);  (factory select); tryoutsim (repository modules) | Not Studied |
| Arc-010 | Modular Monolith | Software Architecture & Design | 4 | Used but Not Verified | `raccoon-coffee:backend/src` `agroledger:backend/src` — (Nest modules) | Not Studied |
| Arc-011 | Event-Driven Architecture | Software Architecture & Design | 6 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Arc-012 | Microservices Fundamentals | Software Architecture & Design | 6 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Arc-013 | Refactoring & Technical Debt | Software Architecture & Design | 4 | Partially Implemented | `bapas-oku:docs/UTANG-TEKNIS.md` `raccoon-coffee:.gitignore` | Not Studied |
| Arc-014 | Architecture Decision Records (ADR) | Software Architecture & Design | 4 | Partially Implemented | `tryoutsim:docs/decisions` | Not Studied |
| Tes-001 | Software Testing Fundamentals | Testing & Quality Engineering | 1 | Implemented | `gawe:backend/tests` `tryoutsim:backend/test` — (44 modules);  (26 files at SHA); raccoon-coffee (RC-01 ignored); agroledger (AGRO-10 none); bapas-oku (BAPAS-11 none) | Not Studied |
| Tes-002 | Unit Testing | Testing & Quality Engineering | 1 | Implemented | `agroledger:backend/src/**/*.check.ts` `gawe:backend/tests` `tryoutsim:backend/test/d2-domain.test.js` — | Not Studied |
| Tes-003 | Integration Testing | Testing & Quality Engineering | 1 | Implemented | `tryoutsim:backend/test/*.db.test.js` `gawe:backend/tests` — raccoon-coffee (not shipped, RC-01) | Not Studied |
| Tes-004 | End-to-End Testing | Testing & Quality Engineering | 1 | Partially Implemented | `tryoutsim:backend/test` — raccoon-coffee (local e2e, untracked);  bapas-oku (none) | Not Studied |
| Tes-005 | Database Testing | Testing & Quality Engineering | 1 | Implemented | `tryoutsim:backend/test` `gawe:backend/tests` — | Not Studied |
| Tes-006 | Mock, Stub & Fake | Testing & Quality Engineering | 1 | Implemented | `gawe:backend/src/gawe/llm/providers/fake.py` `gawe:backend/tests/scripted_provider.py` — tryoutsim (scripts) | Not Studied |
| Tes-007 | Test Isolation | Testing & Quality Engineering | 1 | Partially Implemented | `gawe:backend/src/gawe/db/repo.py` `tryoutsim:backend/test` — (gawe_test_* schemas, drop guard);  raccoon-coffee (RC-01) | Not Studied |
| Tes-008 | Concurrent Testing | Testing & Quality Engineering | 2 | Implemented | `tryoutsim:backend/test` — (concurrency tests) | Not Studied |
| Tes-009 | Regression Testing | Testing & Quality Engineering | 1 | Partially Implemented | gawe:backend/tests (suite exists); agroledger:backend/src/ai/ai.service.ts (no regression test for `abd602b`); tryoutsim | Not Studied |
| Tes-010 | Contract Testing | Testing & Quality Engineering | 2 | Not Found | five-repo file index: no pact/contract-test tool | Not Studied |
| Tes-011 | Code Coverage | Testing & Quality Engineering | 1 | Not Found | five-repo file index: no coverage tool | Not Studied |
| Tes-012 | Code Review | Testing & Quality Engineering | 1 | Not Found | five-repo file index: no CODEOWNERS/PR template | Not Studied |
| Tes-013 | Safe Refactoring | Testing & Quality Engineering | 4 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Tes-014 | Test Automation | Testing & Quality Engineering | 1 | Not Found | five-repo file index: no .github/workflows | Not Studied |
| Tes-015 | Test Data Management: Fixtures & Factories | Testing & Quality Engineering | 1 | Partially Implemented | `gawe:backend/tests/scripted_provider.py` `tryoutsim:backend/test` | Not Studied |
| Sec-001 | Cybersecurity Fundamentals | Cybersecurity | 1 | Partially Implemented | `gawe:backend/src/gawe/security` `raccoon-coffee:backend/src/auth` `bapas-oku:backend/middleware` — | Not Studied |
| Sec-002 | Security Principles | Cybersecurity | 1 | Used but Not Verified | `raccoon-coffee:backend/SECURITY.md` `gawe:docs` — (SECURITY §); — | Not Studied |
| Sec-003 | Threat Modeling | Cybersecurity | 3 | Not Found | five-repo file index: no threat-model file | Not Studied |
| Sec-004 | OWASP Top 10 | Cybersecurity | 3 | Partially Implemented | `gawe:backend/src/gawe/security` `raccoon-coffee:backend/src/uploads` — bapas-oku (BAPAS-01/05/07);  (CSRF/SSRF) | Not Studied |
| Sec-005 | Authentication Security | Cybersecurity | 1 | Needs Improvement | `bapas-oku:backend/middleware/authMiddleware.js` `raccoon-coffee:backend/src/auth/auth.service.ts` `gawe:backend/src/gawe/security/csrf.py` — (BAPAS-01);  (timing-safe) | Not Studied |
| Sec-006 | Authorization & Access Control | Cybersecurity | 1 | Needs Improvement | `bapas-oku:backend/middleware/rbac.js` `raccoon-coffee:backend/src/auth/jwt-auth.guard.ts` — (BAPAS-04/07) | Not Studied |
| Sec-007 | RBAC & Permission Design | Cybersecurity | 3 | Partially Implemented | `bapas-oku:backend/middleware/rbac.js` — | Not Studied |
| Sec-008 | Broken Access Control & IDOR | Cybersecurity | 3 | Needs Improvement | `bapas-oku:backend/middleware/rbac.js` — (BAPAS-04/07); raccoon-coffee (UUIDs) | Not Studied |
| Sec-009 | SQL Injection | Cybersecurity | 1 | Implemented | agroledger:backend/src/people/people.service.ts (`$queryRawUnsafe` with `?` placeholders); tryoutsim (parameterised); gawe:backend/src/gawe/db/repo.py | Not Studied |
| Sec-010 | Cross-Site Scripting (XSS) | Cybersecurity | 3 | Not Found (audited scope only) | five-repo backend file index: no XSS test/sanitizer; frontends not inspected | Not Studied |
| Sec-011 | Cross-Site Request Forgery (CSRF) | Cybersecurity | 3 | Implemented | `gawe:backend/src/gawe/security/csrf.py` `raccoon-coffee:backend/src/auth/jwt-auth.guard.ts` — (RC-04) | Not Studied |
| Sec-012 | Server-Side Request Forgery (SSRF) | Cybersecurity | 3 | Needs Improvement | `agroledger:backend/src/llm/domain/base-url.rules.ts` `gawe:backend/src/gawe/security/url_guard.py` — (AGRO-03) | Not Studied |
| Sec-013 | Password Security & Hashing | Cybersecurity | 1 | Implemented | `bapas-oku:backend/route/authRoute.js` `raccoon-coffee:backend/src/auth/auth.service.ts` `bapas-oku:backend/migrate_passwords.js` — (bcrypt);  (bcrypt + dummy hash) | Not Studied |
| Sec-014 | Session & JWT Security | Cybersecurity | 3 | Needs Improvement | `bapas-oku:backend/route/authRoute.js` `raccoon-coffee:backend/src/auth/auth.service.ts` `gawe:backend/src/gawe/api/routes/session.py` — (BAPAS-01/03);   (GAWE-01) | Not Studied |
| Sec-015 | API Security | Cybersecurity | 3 | Needs Improvement | `bapas-oku:backend/server.js` `gawe:backend/src/gawe/api/app.py` `raccoon-coffee:backend/src/main.ts` — (BAPAS-05 CORS) | Not Studied |
| Sec-016 | Rate Limiting & Abuse Prevention | Cybersecurity | 3 | Partially Implemented | `raccoon-coffee:backend/src/auth/auth.controller.ts` `gawe:backend/src/gawe/jobs/fetch.py` — (@Throttle);  (HostRateLimiter); bapas-oku (none) | Not Studied |
| Sec-017 | Secure File Upload | Cybersecurity | 3 | Implemented | `raccoon-coffee:backend/src/uploads/upload.config.ts` `bapas-oku:backend/route/wajibLaporRoute.js` | Not Studied |
| Sec-018 | Secrets Management | Cybersecurity | 3 | Needs Improvement | `bapas-oku:backend/middleware/authMiddleware.js` `agroledger:backend/src/llm/infrastructure/aes-gcm-secret.cipher.ts` `raccoon-coffee:backend/src/auth/constants.ts` — (BAPAS-01/02) | Not Studied |
| Sec-019 | Encryption Fundamentals | Cybersecurity | 3 | Partially Implemented | `agroledger:backend/src/llm/infrastructure/aes-gcm-secret.cipher.ts` — raccoon-coffee (bcrypt, JWT); gawe (keyring) | Not Studied |
| Sec-020 | TLS/HTTPS | Cybersecurity | 3 | Partially Implemented | `raccoon-coffee:backend/deployment/raccoon-nginx.conf.example` — | Not Studied |
| Sec-021 | Dependency Vulnerability Management | Cybersecurity | 3 | Not Found | five-repo file index: no dependabot/snyk/audit tool | Not Studied |
| Sec-022 | Security Testing | Cybersecurity | 3 | Not Found | five-repo file index: no security tests/scanner | Not Studied |
| Sec-023 | Infrastructure Security Fundamentals | Cybersecurity | 3 | Not Found | five-repo file index: no cloud/IaC files | Not Studied |
| Sec-024 | Cloud Security Fundamentals | Cybersecurity | 3 | Not Found | five-repo file index: no cloud/IaC files | Not Studied |
| Sec-025 | CORS & Browser Security Model | Cybersecurity | 3 | Needs Improvement | `bapas-oku:backend/server.js` `gawe:backend/src/gawe/api/app.py` BAPAS-05 | Not Studied |
| Sec-026 | OAuth 2.0 & OpenID Connect Flows | Cybersecurity | 3 | Not Found | five-repo file index: no OAuth/OIDC flow | Not Studied |
| Dev-001 | DevOps Fundamentals | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-002 | Git Workflow & Branching Strategies | DevOps & CI/CD | 1 | Used but Not Verified | five repos, git history read: main/master only; no policy document | Not Studied |
| Dev-003 | Linux Command Line for Application Operations | DevOps & CI/CD | 1 | Not Found | five-repo file index: no runbook/systemd/deploy script | Not Studied |
| Dev-004 | Environment & Configuration Management | DevOps & CI/CD | 1 | Needs Improvement | `raccoon-coffee:backend/src/config` `gawe:backend/src/gawe/config.py` — agroledger (AGRO-06) | Not Studied |
| Dev-005 | Docker Fundamentals | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-006 | Docker Compose | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-007 | Container Networking & Storage | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-008 | CI/CD Fundamentals | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-009 | GitHub Actions | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-010 | Automated Testing Pipeline | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-011 | Build & Deployment Pipeline | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-012 | Development, Staging & Production Environments | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-013 | Deployment Strategies | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-014 | Rollback Strategies | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-015 | Database Migration During Deployment | DevOps & CI/CD | 5 | Partially Implemented | `gawe:backend/src/gawe/db/repo.py` `tryoutsim:docs/architecture/DEPLOYMENT_AND_BACKUP.md` `raccoon-coffee:backend/deployment/README.md` | Not Studied |
| Dev-016 | Infrastructure as Code Fundamentals | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-017 | Reverse Proxy | DevOps & CI/CD | 5 | Implemented | `raccoon-coffee:backend/deployment/raccoon-nginx.conf.example` | Not Studied |
| Dev-018 | Domain & DNS Fundamentals | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-019 | TLS Certificate Management | DevOps & CI/CD | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Dev-020 | Load Balancing & Health Checking | DevOps & CI/CD | 5 | Partially Implemented | `raccoon-coffee:backend/deployment/raccoon-nginx.conf.example` | Not Studied |
| Dev-021 | DNS Resolution & Failure Modes | DevOps & CI/CD | 5 | Not Found | five-repo file index: no DNS config | Not Studied |
| Rel-001 | Reliability Fundamentals | Reliability Engineering | 2 | Used but Not Verified | `gawe:backend/src/gawe/llm/backoff.py` `raccoon-coffee:backend/src/shutdown` — | Not Studied |
| Rel-002 | Fault Tolerance | Reliability Engineering | 2 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Rel-003 | Error Classification | Reliability Engineering | 1 | Implemented | `gawe:backend/src/gawe/api/errors.py` `tryoutsim:backend/src/routes` — (error registry) | Not Studied |
| Rel-004 | Timeout Management | Reliability Engineering | 2 | Implemented | `agroledger:backend/src/llm/infrastructure/guarded-transport.ts` `gawe:backend/src/gawe/jobs/fetch.py` — bapas-oku (none) | Not Studied |
| Rel-005 | Retry Strategies | Reliability Engineering | 2 | Needs Improvement | `gawe:backend/src/gawe/llm/backoff.py` `agroledger:backend/src/ai/ai.service.ts` — (AGRO-13) | Not Studied |
| Rel-006 | Exponential Backoff & Jitter | Reliability Engineering | 2 | Implemented | `gawe:backend/src/gawe/llm/backoff.py` — | Not Studied |
| Rel-007 | Idempotency | Reliability Engineering | 2 | Implemented | `agroledger:backend/src/settlements/settlements.service.ts` `tryoutsim:backend/src/routes` `gawe:backend/src/gawe/services/discovery_service.py` — (cashTransactionId @unique);  (upsert autosave) | Not Studied |
| Rel-008 | Circuit Breaker | Reliability Engineering | 2 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Rel-009 | Graceful Shutdown | Reliability Engineering | 2 | Partially Implemented | `raccoon-coffee:backend/src/shutdown/shutdown.service.ts` `gawe:backend/src/gawe/api/app.py` — agroledger (AGRO-11) | Not Studied |
| Rel-010 | Graceful Degradation | Reliability Engineering | 2 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Rel-011 | Background Job Reliability | Reliability Engineering | 2 | Implemented | `gawe:backend/src/gawe/services/tasks.py` | Not Studied |
| Rel-012 | Transaction Recovery | Reliability Engineering | 2 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Rel-013 | Failure Handling | Reliability Engineering | 2 | Needs Improvement | `gawe:backend/src/gawe/api/app.py` — tryoutsim (submit partial state TS-01) | Not Studied |
| Rel-014 | Structured Logging | Reliability Engineering | 2 | Partially Implemented | `gawe:backend/src/gawe/logging.py` | Not Studied |
| Rel-015 | Metrics & Monitoring | Reliability Engineering | 2 | Not Found | five-repo file index: no metrics/exporter library | Not Studied |
| Rel-016 | Distributed Tracing | Reliability Engineering | 2 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Rel-017 | Incident Investigation | Reliability Engineering | 2 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Rel-018 | Bulkheads & Resource Isolation | Reliability Engineering | 2 | Not Found | five-repo file index: no bulkhead/resource-pool limit | Not Studied |
| Rel-019 | SLI, SLO, SLA & Error Budgets | Reliability Engineering | 5 | Not Found | five-repo file index: no SLO document | Not Studied |
| Per-001 | Performance Fundamentals | Performance & Scalability | 5 | Used but Not Verified | `gawe:backend/tests/tools/retry_backoff_compare.py` — experiments/retry-backoff-jitter | Not Studied |
| Per-002 | Profiling | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-003 | Bottleneck Identification | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-004 | Database Performance | Performance & Scalability | 5 | Needs Improvement | `agroledger:backend/src/money-transactions/money-transactions.service.ts` — (AGRO-09) | Not Studied |
| Per-005 | N+1 Query Problem | Performance & Scalability | 1 | Partially Implemented | `agroledger:backend/src/sales/sales.service.ts` `raccoon-coffee:backend/src/photos/photos.service.ts` — (include settlements) | Not Studied |
| Per-006 | Caching Fundamentals | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-007 | Redis | Performance & Scalability | 5 | Not Found | all five, file index at pinned SHA: no `redis` match | Not Studied |
| Per-008 | Cache Invalidation | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-009 | Asynchronous Processing | Performance & Scalability | 2 | Implemented | `gawe:backend/src/gawe/services/scheduler.py` `tryoutsim:backend/src` — (generation jobs) | Not Studied |
| Per-010 | Message Queues | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-011 | Load Testing | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-012 | Stress Testing | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-013 | Vertical & Horizontal Scaling | Performance & Scalability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Per-014 | Benchmarking | Performance & Scalability | 5 | Not Found | five-repo file index: no benchmark script or measured report | Not Studied |
| Per-015 | Latency Percentiles & Saturation | Performance & Scalability | 5 | Not Found | five-repo file index: no percentile/saturation measurement | Not Studied |
| Pro-001 | Production Environment Management | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-002 | Application Deployment | Production Engineering & Observability | 5 | Partially Implemented | `raccoon-coffee:backend/deployment/raccoon-api.service.example` | Not Studied |
| Pro-003 | Production Debugging | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-004 | Log Aggregation | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-005 | Application Monitoring | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-006 | Alerting | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-007 | Health Checks | Production Engineering & Observability | 5 | Implemented | `agroledger:backend/src/health/health.controller.ts` `raccoon-coffee:backend/src/health` `gawe:backend/src/gawe/api/app.py` — tryoutsim (start checks) | Not Studied |
| Pro-008 | Resource Monitoring | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-009 | Backup Strategy | Production Engineering & Observability | 5 | Partially Implemented | `raccoon-coffee:backend/deployment/BACKUP.md` `tryoutsim:docs/architecture/DEPLOYMENT_AND_BACKUP.md` — | Not Studied |
| Pro-010 | Disaster Recovery | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-011 | Incident Management | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-012 | Production Maintenance | Production Engineering & Observability | 5 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Pro-013 | Postmortems & Incident Review | Production Engineering & Observability | 5 | Not Found | five-repo file index: no postmortem document | Not Studied |
| Sys-001 | Requirement Analysis | System Design & Engineering Judgment | 6 | Partially Implemented | `tryoutsim:docs/product/PRD.md` `bapas-oku:docs/02-kebutuhan-sistem.md` — | Not Studied |
| Sys-002 | Functional & Non-Functional Requirements | System Design & Engineering Judgment | 6 | Partially Implemented | `tryoutsim:docs/product/PRD.md` | Not Studied |
| Sys-003 | API Design | System Design & Engineering Judgment | 6 | Implemented | `raccoon-coffee:backend/src` `tryoutsim:backend/src/routes` `gawe:backend/src/gawe/api` — (envelope + pagination) | Not Studied |
| Sys-004 | Database Design | System Design & Engineering Judgment | 6 | Needs Improvement | `agroledger:backend/prisma/schema.prisma` `bapas-oku:backend/sql/bapasoku.sql` AGRO-01 AGRO-02 BAPAS-08 BAPAS-09 | Not Studied |
| Sys-005 | Component Design | System Design & Engineering Judgment | 6 | Used but Not Verified | `gawe:backend/src/gawe` — (layers); tryoutsim (modules) | Not Studied |
| Sys-006 | System Architecture Design | System Design & Engineering Judgment | 6 | Used but Not Verified | `gawe:backend/src/gawe/api/app.py` `agroledger:backend/src/app.module.ts` | Not Studied |
| Sys-007 | Capacity Estimation | System Design & Engineering Judgment | 6 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Sys-008 | Scalability Considerations | System Design & Engineering Judgment | 6 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Sys-009 | Consistency & Availability Trade-offs | System Design & Engineering Judgment | 6 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Sys-010 | Multi-Tenant Architecture | System Design & Engineering Judgment | 6 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Sys-011 | Event-Driven System Design | System Design & Engineering Judgment | 6 | Not Found | five-repo file index at pinned SHA: no matching file | Not Studied |
| Sys-012 | Failure Scenario Analysis | System Design & Engineering Judgment | 6 | Partially Implemented | `raccoon-coffee:DEPLOYMENT_READINESS_REVIEW.md` `gawe:docs` — tryoutsim (submit partial-state risk TS-01) | Not Studied |
| Sys-013 | Engineering Trade-offs | System Design & Engineering Judgment | 6 | Used but Not Verified | `tryoutsim:docs/product/PRD.md` `agroledger:docs/BUSINESS-RULES.md` | Not Studied |
| Sys-014 | Technical Decision Making | System Design & Engineering Judgment | 6 | Partially Implemented | `tryoutsim:docs/decisions` `bapas-oku:docs/UTANG-TEKNIS.md` | Not Studied |

## Legacy knowledge-gap assessment (2026-12-05, four projects)

Preserved verbatim from the pre-redesign `ENGINEERING-KNOWLEDGE-GAPS.md`; it is the historical basis for the Implementation column and for the first experiments. A concept can be Verified in code without being understood.

Consolidated assessment across AgroLedger, TryoutSim, Raccoon Coffee and Gawe, 2026-12-05. **Implementation status is not learning status.** A concept can be Verified in code — i.e. implemented and inspected — without being understood at the level needed to explain its internals, predict its failure modes and make trade-offs. The learning mapping is recorded separately per topic in the domain READMEs.

Format for each gap: **Topic** · Evidence · Why it matters · Learning domain · Priority · Suggested exercise.

Priority scale: **P1** (study next), **P2** (after the current core block), **P3** (when a project needs it).

---

## A. Demonstrated in Projects

Concepts with verified implementation evidence. These are candidates for **Revisiting** — the case studies record them, but deeper study (isolation levels, failure behavior) is still required.

| Topic | Evidence | Learning domain | Priority |
|---|---|---|---|
| Database transactions with row locks | AgroLedger `paySettlement`, `settleSale` use `FOR UPDATE` + status claims ([tx](projects/case-studies/agroledger.md)) | 04 → Transactions / Locking | P1 |
| Optimistic state claims | `updateMany where status = …` → `count === 0` checks (AgroLedger, TryoutSim) | 06 → Race conditions | P1 |
| Composite unique constraints as dedup keys | `@@unique([saleId, workerId])`, `AnswerSheet @@id([sessionId, questionId])` | 04 → Constraints | P1 |
| DB-level CHECK / triggers | TryoutSim migration ([db](projects/case-studies/tryoutsim.md) §2) | 04 → Constraints | P1 |
| Idempotent handlers | AgroLedger `paySettlement` returns already-paid unchanged; TryoutSim upsert autosave | 03 → Idempotency | P1 |
| JWT with server-side revocation | Raccoon `tokenVersion` ([security](projects/case-studies/raccoon-coffee.md) §1) | 08 → JWT / Session management | P1 |
| CSRF double-submit | Raccoon guard | 08 → CSRF | P1 |
| Upload content validation | Raccoon `verifyUploadedImage` | 08 → Input validation | P1 |
| SSRF guard with DNS pinning | AgroLedger `guarded-transport.ts` | 08 → SSRF | P2 |
| Secrets at rest (AES-GCM) and OS credential store | AgroLedger `aes-gcm-secret.cipher.ts`; TryoutSim `secrets/` | 08 → Secrets management | P2 |
| Frozen-snapshot scoring | TryoutSim `SessionSnapshot` | 04 → Schema design | P1 |
| Pure domain rules + colocated checks | AgroLedger `*.check.ts`; Raccoon isolated tests | 12 → Unit testing | P1 |
| Hand-written HTTP layer | TryoutSim `http/server.js` | 03 → Request lifecycle | P1 |
| Graceful shutdown | Raccoon `ShutdownService` | 11 → Graceful degradation | P2 |
| Migrations with data backfill + verification | AgroLedger SIGNAL procedure migration | 04 → Migrations | P2 |

| CSRF bound to a server-side session | Gawe `validate_csrf` header==cookie==session token ([data](projects/case-studies/gawe.md) §1) | 08 → CSRF | P1 |
| SSRF guard with `ipaddress` classification | Gawe `url_guard.py` blocks private/loopback/link-local/multicast/reserved after DNS | 08 → SSRF | P1 |
| Loopback enforced in configuration | Gawe `ServerConfig.only_loopback` ([data](projects/case-studies/gawe.md) S1) | 00 → Configuration management | P1 |
| Crash recovery for background tasks | Gawe heartbeat + `reap_stale` at startup ([be](projects/case-studies/gawe.md) §2) | 11 → Failure handling | P2 |
| Consent-gated external calls | Gawe `ConsentStore.require()` before every cloud LLM call | 08 → Data handling | P2 |
| Python sync-handler/threadpool model | Gawe FastAPI routes are sync `def`; DB driver is blocking ([be](projects/case-studies/gawe.md) §3) | 01 → Event loops | P1 |


## B. Implemented but Needs Improvement

Concepts that exist with weaknesses or incomplete safeguards.

| Topic | Evidence | Why it matters | Learning domain | Priority |
|---|---|---|---|---|
| Lock ordering | AgroLedger `lock-order.ts` exists but `respectsLockOrder` is never called; owner-pay race ([tx](projects/case-studies/agroledger.md) R1) | Documented discipline without enforcement is a false sense of safety | 06 → Deadlocks | **P1** |
| Read-then-act outside a transaction | `createOpeningBalance` (AgroLedger R2) | Classic duplicate-row bug | 06 → Race conditions | **P1** |
| Submit state transition ordering | TryoutSim writes score before claiming status ([workflow](projects/case-studies/tryoutsim.md)) | Partial state on failure | 06 → Concurrent state transitions | **P1** |
| Server-owned fields | AgroLedger accepts client `Sale.status`; TryoutSim correctly ignores client `elapsedActiveMs` | Mass assignment | 03 → Input validation | **P1** |
| Time limit enforcement | TryoutSim checks in autosave, not submit | Client controls the rule | 03 → Request lifecycle | P2 |
| Moderation state machine | Raccoon `moderatePhoto` sets any status; pending images servable | Content could be public before approval | 09 → Domain modeling | P2 |
| Authentication design | AgroLedger has none at all; TryoutSim chose none deliberately; Raccoon does it well | The contrast is the lesson | 08 → Authentication / Authorization | **P1** |
| Error contract | AgroLedger relies on Nest defaults; TryoutSim has an error registry | Consistency across services | 03 → API contracts | P2 |
| Connection pooling | AgroLedger hardcodes `connectionLimit: 5` and DB credentials | Pool exhaustion | 04 → Connection pooling | P2 |
| Caching / cache headers | AgroLedger reads whole ledger; Raccoon no `no-store`; TryoutSim no `Cache-Control` | No caching strategy in any project | 05 → Caching fundamentals; 03 → HTTP caching | P2 |

| Retry jitter | **Fixed in Gawe `2204058`** (exponential + full jitter, `Retry-After`); measured ~72% lower peak retry bucket at 500 callers. **AgroLedger retry-contract mismatch fixed in `abd602b`** (`httpStatus` vs inherited `status = 400`). Neither has a permanent regression test yet. | Both were textbook retry bugs | 11 → Exponential backoff | Done (Gawe, AgroLedger) / test follow-up **P2** |
| Task claiming without a row lock | Gawe `TaskStore` checks status then updates ([be](projects/case-studies/gawe.md) §2) | Third instance of read-then-act | 06 → Race conditions | P2 |
| Session lifetime management | Gawe's session dict never removes expired entries | Unbounded per-process state | 08 → Session management | P2 |


## C. Not Yet Demonstrated

Backend concepts with no implementation evidence in any inspected project.

| Topic | Why it matters | Learning domain | Priority | Exercise |
|---|---|---|---|---|
| Metrics + distributed tracing (OpenTelemetry) | All three projects are blind once deployed | 13 → Metrics / Tracing | **P1** | Instrument one service with OTel; produce one trace + one p99 dashboard |
| Structured logging / correlation IDs | Failures cannot be reconstructed (Gawe has request-id passthrough + error logging, but no correlation into queries) | 13 → Structured logging | **P1** | Add request-id logging and a log query that answers "what happened to request X?" |
| Timeouts, retries with backoff, circuit breakers | Gawe has timeout + jittered retry (no breaker). AgroLedger's LLM retry was broken (`error.status` vs `httpStatus`) and is **fixed in `abd602b`**; no timeouts on that path and no breaker. | 11 → Retries / Backoff / Circuit breakers | **P1** | Add a timeout + circuit breaker to AgroLedger's LLM client; test against a flaky fake server |
| Rate limiting / load shedding | Only Raccoon's login throttle | 03 → Rate limiting | P2 | Implement token bucket + backpressure in a toy service; load-test it |
| Message queues / event-driven patterns (outbox) | None of the three emits events | 07 → Outbox, idempotent consumers | P2 | Add an outbox table and a consumer to TryoutSim's `Notification` |
| Cursor pagination done correctly | AgroLedger's CSV cursor is buggy | 03 → Pagination | **P1** | Fix and test cursor pagination under ties |
| Property-based / fuzz testing | None | 12 → Property-based / Fuzz | P2 | Fuzz TryoutSim's `parseBody` and AgroLedger's DTO pipes |
| Load testing / benchmarking | No measurements exist in any project | 13 → Benchmarking / Load testing | **P1** | Benchmark one hot endpoint; record environment |
| Reverse proxy / Nginx configuration | Assumed in Raccoon, untested | 14 → Nginx / Reverse proxies | P2 | Put one project behind Nginx; test forwarding and timeouts |
| Containers | None | 14 → Docker | P2 | Containerize TryoutSim (it is already local-first and loopback-bound) |

## D. Requires Deeper Understanding

Concepts that appear in implementation but need study of internals, trade-offs or failure behavior before they can be defended in an interview or a design review.

| Topic | Evidence | What is not yet established | Learning domain | Priority |
|---|---|---|---|---|
| MVCC and isolation levels | AgroLedger uses `ReadCommitted` with `FOR UPDATE`; no analysis of phantom reads or lock scope | Whether the chosen isolation is sufficient for each workflow | 04 → MVCC / Isolation levels | **P1** |
| InnoDB / PostgreSQL lock internals | `FOR UPDATE` used as a primitive | What each lock actually protects; gap locks; deadlock detection | 04 → Locking | **P1** |
| Prisma transaction semantics | `$transaction` used widely | Interaction of Prisma transactions with `$queryRaw` locks and with the connection pool | 01 → Runtime; 04 → Transactions | P2 |
| BCrypt cost and slow hashing | Raccoon uses `bcryptjs` cost 10 | Why cost factors, salts, and timing matter at scale; bcryptjs vs native bcrypt | 08 → Password hashing | P2 |
| JSON snapshots and schema evolution | TryoutSim stores JSON columns | Querying, size limits, migration of snapshots | 04 → Storage engines | P3 |
| OS credential store | TryoutSim DPAPI | The lifetime of the credential; how the store relates to user sessions | 08 → Secrets | P3 |
| Runtime memory/GC behavior | Node backends | Why Node lives on one thread; event-loop starvation under CPU work | 01 → Event loops / Runtime | P2 |
| Decimal arithmetic in JS | AgroLedger computes money in `Number` | Representing money exactly; rounding policies | 04 → Schema design; 01 → Type systems | **P1** |

| Python threading & the GIL | Gawe uses `ThreadPoolExecutor` for network fetches | Why it helps (I/O) and where it stops (CPU); what "async" would change | 01 → Runtime / 06 → Thread pools | **P1** |
| FastAPI middleware ordering & exception flow | Gawe 500 handler invoked twice; CSRF formatted outside `ApiError` | Debuggability; side effects in handlers | 03 → Middleware | P2 |

---

## What to study next (ordered)

Recommended because they are the recurring weak points across the actual projects:

1. **Transactions and concurrency** (04 + 06): isolation levels, lock ordering enforcement, read-then-act races — reproduces AgroLedger R1/R2 and TryoutSim submit ordering.
2. **Observability basics** (13): structured logging, request ids, metrics — zero coverage in all three projects.
3. **Reliability primitives** (11): timeouts, backoff, circuit breaker — the broken retry in AgroLedger (since fixed) shows this is worth its own topic; the breaker remains unbuilt.
4. **Pagination correctness** (03): the AgroLedger CSV cursor bug is a ready-made experiment.
5. **Authentication and authorization** (08): AgroLedger's absence and Raccoon's presence form a before/after pair.

Do not start on 07, 10, 14 until the above are recorded in this repository.
