# Engineering Knowledge Gaps

Consolidated assessment across AgroLedger, TryoutSim, Raccoon Coffee and Gawe, 2026-12-05. **Implementation status is not learning status.** A concept can be Verified in code — i.e. implemented and inspected — without being understood at the level needed to explain its internals, predict its failure modes and make trade-offs. The learning mapping is recorded separately per topic in the domain READMEs.

Format for each gap: **Topic** · Evidence · Why it matters · Learning domain · Priority · Suggested exercise.

Priority scale: **P1** (study next), **P2** (after the current core block), **P3** (when a project needs it).

---

## A. Demonstrated in Projects

Concepts with verified implementation evidence. These are candidates for **Revisiting** — the case studies record them, but deeper study (isolation levels, failure behavior) is still required.

| Topic | Evidence | Learning domain | Priority |
|---|---|---|---|
| Database transactions with row locks | AgroLedger `paySettlement`, `settleSale` use `FOR UPDATE` + status claims ([tx](../project-case-studies/agroledger/transactions-and-concurrency.md)) | 04 → Transactions / Locking | P1 |
| Optimistic state claims | `updateMany where status = …` → `count === 0` checks (AgroLedger, TryoutSim) | 06 → Race conditions | P1 |
| Composite unique constraints as dedup keys | `@@unique([saleId, workerId])`, `AnswerSheet @@id([sessionId, questionId])` | 04 → Constraints | P1 |
| DB-level CHECK / triggers | TryoutSim migration ([db](../project-case-studies/tryoutsim/database-and-api.md) §2) | 04 → Constraints | P1 |
| Idempotent handlers | AgroLedger `paySettlement` returns already-paid unchanged; TryoutSim upsert autosave | 03 → Idempotency | P1 |
| JWT with server-side revocation | Raccoon `tokenVersion` ([security](../project-case-studies/raccoon-coffee/security-review.md) §1) | 08 → JWT / Session management | P1 |
| CSRF double-submit | Raccoon guard | 08 → CSRF | P1 |
| Upload content validation | Raccoon `verifyUploadedImage` | 08 → Input validation | P1 |
| SSRF guard with DNS pinning | AgroLedger `guarded-transport.ts` | 08 → SSRF | P2 |
| Secrets at rest (AES-GCM) and OS credential store | AgroLedger `aes-gcm-secret.cipher.ts`; TryoutSim `secrets/` | 08 → Secrets management | P2 |
| Frozen-snapshot scoring | TryoutSim `SessionSnapshot` | 04 → Schema design | P1 |
| Pure domain rules + colocated checks | AgroLedger `*.check.ts`; Raccoon isolated tests | 12 → Unit testing | P1 |
| Hand-written HTTP layer | TryoutSim `http/server.js` | 03 → Request lifecycle | P1 |
| Graceful shutdown | Raccoon `ShutdownService` | 11 → Graceful degradation | P2 |
| Migrations with data backfill + verification | AgroLedger SIGNAL procedure migration | 04 → Migrations | P2 |

| CSRF bound to a server-side session | Gawe `validate_csrf` header==cookie==session token ([data](../project-case-studies/gawe/security-and-data.md) §1) | 08 → CSRF | P1 |
| SSRF guard with `ipaddress` classification | Gawe `url_guard.py` blocks private/loopback/link-local/multicast/reserved after DNS | 08 → SSRF | P1 |
| Loopback enforced in configuration | Gawe `ServerConfig.only_loopback` ([data](../project-case-studies/gawe/security-and-data.md) S1) | 00 → Configuration management | P1 |
| Crash recovery for background tasks | Gawe heartbeat + `reap_stale` at startup ([be](../project-case-studies/gawe/backend-engineering.md) §2) | 11 → Failure handling | P2 |
| Consent-gated external calls | Gawe `ConsentStore.require()` before every cloud LLM call | 08 → Data handling | P2 |
| Python sync-handler/threadpool model | Gawe FastAPI routes are sync `def`; DB driver is blocking ([be](../project-case-studies/gawe/backend-engineering.md) §3) | 01 → Event loops | P1 |


## B. Implemented but Needs Improvement

Concepts that exist with weaknesses or incomplete safeguards.

| Topic | Evidence | Why it matters | Learning domain | Priority |
|---|---|---|---|---|
| Lock ordering | AgroLedger `lock-order.ts` exists but `respectsLockOrder` is never called; owner-pay race ([tx](../project-case-studies/agroledger/transactions-and-concurrency.md) R1) | Documented discipline without enforcement is a false sense of safety | 06 → Deadlocks | **P1** |
| Read-then-act outside a transaction | `createOpeningBalance` (AgroLedger R2) | Classic duplicate-row bug | 06 → Race conditions | **P1** |
| Submit state transition ordering | TryoutSim writes score before claiming status ([workflow](../project-case-studies/tryoutsim/exam-workflow.md)) | Partial state on failure | 06 → Concurrent state transitions | **P1** |
| Server-owned fields | AgroLedger accepts client `Sale.status`; TryoutSim correctly ignores client `elapsedActiveMs` | Mass assignment | 03 → Input validation | **P1** |
| Time limit enforcement | TryoutSim checks in autosave, not submit | Client controls the rule | 03 → Request lifecycle | P2 |
| Moderation state machine | Raccoon `moderatePhoto` sets any status; pending images servable | Content could be public before approval | 09 → Domain modeling | P2 |
| Authentication design | AgroLedger has none at all; TryoutSim chose none deliberately; Raccoon does it well | The contrast is the lesson | 08 → Authentication / Authorization | **P1** |
| Error contract | AgroLedger relies on Nest defaults; TryoutSim has an error registry | Consistency across services | 03 → API contracts | P2 |
| Connection pooling | AgroLedger hardcodes `connectionLimit: 5` and DB credentials | Pool exhaustion | 04 → Connection pooling | P2 |
| Caching / cache headers | AgroLedger reads whole ledger; Raccoon no `no-store`; TryoutSim no `Cache-Control` | No caching strategy in any project | 05 → Caching fundamentals; 03 → HTTP caching | P2 |

| Retry jitter | **Fixed in Gawe `2204058`** (exponential + full jitter, `Retry-After`); measured ~72% lower peak retry bucket at 500 callers. **AgroLedger retry-contract mismatch fixed in `abd602b`** (`httpStatus` vs inherited `status = 400`). Neither has a permanent regression test yet. | Both were textbook retry bugs | 11 → Exponential backoff | Done (Gawe, AgroLedger) / test follow-up **P2** |
| Task claiming without a row lock | Gawe `TaskStore` checks status then updates ([be](../project-case-studies/gawe/backend-engineering.md) §2) | Third instance of read-then-act | 06 → Race conditions | P2 |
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
