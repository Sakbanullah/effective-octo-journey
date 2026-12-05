# AgroLedger — Transactions and Concurrency

> Back to [case study](README.md). Traces the financial workflows from input to stored state. Evidence: `backend/src/sales/sales.service.ts`, `settlements/settlements.service.ts`, `owner-settlements/owner-settlements.service.ts`, `credit/credit.service.ts`, `money-transactions/money-transactions.service.ts`, `common/lock-order.ts`, read 2026-12-05.

## 1. The money model

Every movement of money is a `MoneyTransaction` row: `type` IN or OUT, a `category` (`HARVEST_SALE`, `OWNER_SETTLEMENT`, `SALE_CANCELLATION`, `OPENING_BALANCE`, expenses), an amount and an optional `farmId`. Worker deductions are not cash movements; they are `CreditTransaction` rows of type PAYMENT against the worker's `CreditAccount`. Cash position is the sum of `MoneyTransaction` rows (`MoneyTransactionsService.getCashPosition`).

Ownership: a farm is `OWN` or `RELATIVE`. For a RELATIVE farm, the gross `HARVEST_SALE` income is money belonging to the relative (it passes through), and only the commission is the user's. `flowRoleFor` (`financial-explorer/money-flow-role.ts`) marks `HARVEST_SALE` rows of RELATIVE farms `PASSTHROUGH` and `signedOwnCash` gives them zero cash effect.

## 2. Workflow A — Rubber (Karet) sale → worker settlement → owner payment

| Stage | Function | Transaction / lock | What can go wrong |
|---|---|---|---|
| Create draft sale | `SalesService.create` | **None** — farm read, then `sale.create`, both outside a transaction | Farm ownership can change between read and write; `Sale.ownershipType` is a snapshot of whatever `farm.ownershipType` was at that instant |
| Record workers and weighings | `RubberWorkersService.saveDraftWorkers` / `saveScannedWorkers` / `finalizeDraftWorkers` | `$transaction` | `RubberWorkersService.create` reads `this.prisma` inside the `$transaction` callback, so those reads do **not** participate in the transaction |
| Confirm sale | `SalesService.confirmSale` | `$transaction`; claim `updateMany where status=PENDING` | Gross income written at `transactionDate: new Date()` instead of the sale date. Karet requires `Σ worker weight = totalWeightKg` compared with `!==` on floating point |
| Compute and create settlement rows | `SettlementsService.confirmSettlement` / `confirmSaleSettlements` | `$transaction(ReadCommitted)`; locks `CreditAccount` rows `FOR UPDATE` | Duplicate prevention relies on reading existing rows (`existingSettlements.length`) rather than a unique claim. The `@@unique([saleId, workerId])` saves it at the database if the pre-check races |
| Pay one settlement | `SettlementsService.paySettlement` | `$transaction`; `Sale FOR UPDATE` then `Settlement FOR UPDATE`; claim `status → PAID_OUT` | Correct order and correct idempotency: an already-paid settlement is returned as-is |
| Pay all settlements of a sale | `SettlementsService.settleSale` | locks `Sale`, settlements ascending, then `CreditAccount` | Shares `settleOne`, which re-checks the dedup reference and recomputes outstanding from credit transactions |
| Pay an owner | `OwnerSettlementsService.payOwnerSettlement` | `OwnerSettlement FOR UPDATE` only | Does not lock the Sale; see the race in §4 |

The implementation is deliberate and well commented: the block at `settlements.service.ts` L329–347 states the guards in order, explains why `net = 0` writes no cash row (`SETTLED_BY_OFFSET`), and why a retry is safe. This is one of the strongest parts of the codebase and the clearest example of transactional thinking to learn from.

## 3. The lock order

`common/lock-order.ts` declares:

```text
Sale → Settlement → CreditAccount → OwnerSettlement
```

with a list of the current callers. This is the right shape: a fixed order plus a written list of who participates, so a new lock site can check itself against it.

**Problem:** the exported helper `respectsLockOrder` is **never imported**. The order is a comment, not a constraint. Nothing catches a new path that locks `CreditAccount` before `Settlement`. A small unit test that scans service source for `FOR UPDATE` statements and asserts the order would turn the comment into a check.

**Learning connection:** [06 → Deadlocks](../../06-concurrency-and-parallelism/README.md#topics).

## 4. Verified races and gaps

| # | Scenario | Evidence | Classification |
|---|---|---|---|
| R1 | **Owner payout vs. sale cancellation.** `cancelSale` reads owner settlements and calls `cancellationBlocker` (refuses if `settledAmount > 0`) **before** it takes any lock (L543–565), then locks `Sale` and `Settlement` (L572–581). `payOwnerSettlement` locks only `OwnerSettlement` (L103–105) and never the Sale or the Sale's settlement rows; `cancellationBlocker`'s stated guard is `settledAmount` on the OwnerSettlement row. A payout committing between the blocker read and the `Sale FOR UPDATE` claim therefore lands on a sale that is then cancelled, with no reversal path. The comment at L567–571 justifies the order on the assumption that "a payment locks in the same order" — the settlement payment does, but the owner payment does not. | `sales.service.ts` L543–589; `owner-settlements.service.ts` L92–170 | **Confirmed defect** (the interleaving is permitted by the read-then-lock sequence; a rolled-back-transaction check can demonstrate it) |
| R2 | **Duplicate opening balance.** `createOpeningBalance` does `findFirst` then `create` with no transaction and no unique constraint, so two concurrent calls both pass the check and both insert. | `money-transactions.service.ts` `createOpeningBalance` | **Confirmed defect** (single-process concurrency suffices) |
| R3 | **Partial writes in sale creation.** `SalesService.create` reads the farm and inserts the sale without a transaction, and accepts a client-supplied `status` (`createSaleDto.status ?? 'PENDING'`). A client can create a sale directly in `COMPLETED`. | `sales.service.ts` `create`, L96–125 | **Confirmed** (mass assignment) |
| R4 | **Historical reclassification.** `flowRoleFor` is fed `farmOwnershipType` taken from the live `Farm.ownershipType` (`financial-explorer.service.ts` select `row.farm?.ownershipType`), not the `Sale.ownershipType` snapshot. Renaming a farm from `OWN` to `RELATIVE` retroactively turns its past HARVEST_SALE income into passthrough. | `financial-explorer.service.ts` L65, L276, L386 | **Confirmed** (logic reading live relation) |
| R5 | **Two income figures.** `/reports/finance-summary` sums every `IN` row including RELATIVE HARVEST_SALE gross; the financial explorer excludes passthrough. The same ledger shows two different incomes depending on the endpoint. | `reports.service.ts` `getFinanceSummary` loop over `moneyTransaction.findMany`; compare `financial-explorer.calculator.ts` `summarize`/`signedOwnCash` | **Confirmed defect (inconsistency)** |
| R6 | **Read-Modify-Write on settlement rows** in `confirmSaleSettlements`: reads existing settlements, then creates. Protected only by the unique constraint. | `settlements.service.ts` `confirmSaleSettlements` | Needs improvement (the DB constraint is the real guard) |

## 5. Query-level performance risks

- `FinancialExplorerService.rowsUntil` loads **every** money row up to the end date into memory for summaries and category breakdowns (`financial-explorer.service.ts` L56).
- `getTransactions` runs an additional `findMany(where: {})` selecting all rows to map flow roles (L265–279).
- `streamTransactionsCsv` orders by `transactionDate DESC, id DESC` but paginates with `cursor: { id }` only. Prisma's cursor is a position in the keyset; with a composite order the cursor must match the composite sort, so rows that share a date can be skipped or repeated across pages.

| Finding | Classification |
|---|---|
| Full-ledger in-memory reads on every summary | Performance concern (grows linearly with history) |
| CSV cursor mixes keyset keys | **Confirmed defect** |

**Learning connection:** [04 → Pagination](../../03-http-and-api-engineering/README.md#topics) (cursor pagination) and [13 → Latency analysis](../../13-performance-and-observability/README.md#topics).

## 6. What this teaches

The settlement code shows good transaction design: a claim on state (`updateMany where status = …`), row locks in a documented order, and idempotent retry behavior. The gaps all share one shape: **a rule enforced in code that the database does not also enforce, or a read taken outside the transaction that later matters inside it.** R1, R2, R4 and R5 are all instances of that shape. The study path that follows from this file is [06 → Race conditions](../../06-concurrency-and-parallelism/README.md#topics), then a written experiment: reproduce R2 and R1 against a local database inside a rolled-back transaction, exactly as the existing `*.check.ts` scripts do.
