# AgroLedger — Lessons Learned

> Back to [case study](README.md).

## 1. What is genuinely strong

1. **The settlement payment path.** `SettlementsService.paySettlement` locks `Sale` then `Settlement`, re-reads under the lock, returns an already-paid settlement unchanged, and claims the transition with `updateMany where status = …`. The comment block above it (`settlements.service.ts` L329–347) reads as a checklist of the failure modes it addresses. This is the code to re-read when studying [04 → Transactions](../../04-database-engineering/README.md#topics) and [06 → Race conditions](../../06-concurrency-and-parallelism/README.md#topics).
2. **Lock order written down.** `common/lock-order.ts` names the order and lists every caller. The design is right even though the check is missing.
3. **Db constraint verification in migrations.** `20261125120000_settlement_backfill_payment_shapes` enforces the backfill shapes with a `SIGNAL` procedure. Data migrations get the same care as code.
4. **Pure rule modules.** `sale-status.ts`, `settlement-status.ts`, `money-flow-role.ts` are pure functions, each with a runnable check. Easy to read, easy to test.
5. **Rolled-back-transaction checks.** `sawit-flow.check.ts` creates fixtures inside a transaction it then rolls back, so the check could run against a real schema without leaving state. A reusable pattern.
6. **Secret handling.** AES-GCM at rest, redaction in responses, transport centralized in one class.

## 2. What is weak, and the shape of each weakness

| Weakness | Shape | Consequence |
|---|---|---|
| No authentication | Absent feature, schema-only | Every write endpoint is open |
| Rules enforced only in application code | Code rule vs. database rule (`Sale.status` is a free String) | The database accepts impossible states |
| Reads outside the transaction / lock that later matter | Read-then-act against a lock held elsewhere (cancel vs. owner pay, opening balance) | Interleavings produce states the design intended to forbid |
| Duplicated truth across endpoints | Two income calculations (explorer vs. reports) | The app tells two different stories about the same money |
| Derived values cached in columns | `outstandingAmount`, `settledAmount`, `ownerShareAmount` | Stale if any writer misses an update |
| Not enforced policy | SSRF policy split across two functions with different ranges | Allow/deny depends on which function is called |

Each one is a common backend pattern failure, not a unique bug: a rule living in only one layer, or two implementations of the same rule drifting apart.

## 3. What to study next, from this evidence

| Learning topic | Source evidence | Depth |
|---|---|---|
| [06 Concurrency → Race conditions](../../06-concurrency-and-parallelism/README.md#topics) | R1, R2 in [transactions](transactions-and-concurrency.md) | Deep dive |
| [04 Database → Constraints](../../04-database-engineering/README.md#topics) and [Isolation levels](../../04-database-engineering/README.md#topics) | D1, `ReadCommitted` usage | Deep dive |
| [08 Security → Authentication / Authorization](../../08-security-engineering/README.md#topics) | §2 of [api-and-security](api-and-security.md) | Core |
| [08 Security → SSRF](../../08-security-engineering/README.md#topics) | §4 of [api-and-security](api-and-security.md) | Deep dive |
| [03 → Pagination](../../03-http-and-api-engineering/README.md#topics) | CSV cursor defect, §5 of [transactions](transactions-and-concurrency.md) | Core |
| [09 → Hexagonal Architecture](../../09-software-architecture/README.md#topics) | `src/llm` vs `src/ai` boundary | Deep dive |

## 4. Experiments this project makes possible (not run)

Each of these is a `*.check.ts` in the same style the project already uses — inside a transaction that is rolled back, against a local database:

1. **Opening balance race.** Two concurrent `createOpeningBalance` calls; assert two rows exist. Proves R2.
2. **Cancel vs. owner pay.** Interleave `payOwnerSettlement` between the `cancellationBlocker` read and the `Sale FOR UPDATE` in `cancelSale`; assert a cancelled sale with `settledAmount > 0`. Proves R1.
3. **Cursor pagination.** Generate rows with identical `transactionDate` across a page boundary; export CSV; compare row count and IDs. Proves the CSV defect.
4. **Passthrough drift.** Rename a farm's `ownershipType` after sales; assert the explorer's historical income total changes. Proves R4.

These are recorded here as questions to answer, not as findings. Run them before writing them up as a benchmark or experiment record.

## 5. Honest summary

AgroLedger is a real application with real domain modeling, and the settlement path shows genuine transactional reasoning. It is not production-ready: it has no authentication, its security policy has holes, and several invariants exist only in code that can be bypassed by timing or by a client. The gaps are exactly the topics in [PROJECT-ENGINEERING-MATRIX.md](../PROJECT-ENGINEERING-MATRIX.md) that come out "Needs Improvement".
