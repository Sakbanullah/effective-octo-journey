# AgroLedger — Database Engineering

> Back to [case study](README.md). Evidence from `backend/prisma/schema.prisma` and `backend/prisma/migrations/` as inspected on 2026-12-05.

## 1. Schema overview

Twenty models. The financial core:

```text
Farm ─┬─ Harvest
      ├─ Sale ─┬─ RubberSaleWorker ─ RubberSaleWorkerWeighing
      │        ├─ Settlement ─ SettlementReconciliation
      │        ├─ OwnerSettlement
      │        ├─ SaleCancellation  (SetNull on the sale)
      │        └─ ScanDocument ─ ScanResult
      └─ MoneyTransaction (optional farmId)

Person ─ CreditAccount ─ CreditTransaction
User ─ MoneyTransaction.createdBy (nullable)
```

`MoneyTransaction` is the cash ledger: one row per movement of money, `type` IN/OUT, `category`, `amount Decimal(12,2)`, `referenceType`/`referenceId` pointing at the business object that caused it.

Prisma relations are mostly `onDelete: Restrict` for financial parents (`Sale.farm`, `Sale.commodity`, `Settlement.worker`), which is the right default: a farm or person with financial history should not disappear.

## 2. What the schema does well

| Strength | Evidence | Learning topic |
|---|---|---|
| Composite uniqueness prevents duplicate business rows | `Settlement @@unique([saleId, workerId])`, `OwnerSettlement @@unique([saleId, ownerId])`, `RubberSaleWorker @@unique([saleId, workerId])`, `FarmOwner @@unique([farmId, personId])` | [04 → Constraints](../../04-database-engineering/README.md#topics) |
| Dedup keys on payment links | `Settlement.cashTransactionId @unique`, `creditTransactionId` unique | [04 → Transactions](../../04-database-engineering/README.md#topics) |
| Snapshot of price/share on the money row | `SaleCancellation.totalWeightKg`, `pricePerKg` frozen when a completed sale is cancelled | [04 → Database schema design](../../04-database-engineering/README.md#topics) |
| Restrict over cascade where history matters | `Sale.farm` Restrict, `Sale.commodity` Restrict, `MoneyTransaction.farm` SetNull | [04 → Constraints](../../04-database-engineering/README.md#topics) |
| Ledger indexes | `MoneyTransaction @@index` on `transactionDate`, `type`, `category`, `farmId` | [04 → B-Tree](../../04-database-engineering/README.md#topics) |
| Raw expression index Prisma cannot express | migration `20261117000000_add_person_name_unique_index` creates a `UNIQUE INDEX … LOWER(TRIM(name))` so "Budi" and " budi " collide | [04 → Indexing](../../04-database-engineering/README.md#topics) |

The practice of noting, in a migration, that Prisma cannot represent an index and writing it by hand is exactly right: generated migrations that rebuild the table would drop it.

## 3. Findings

| # | Finding | Evidence | Classification |
|---|---|---|---|
| D1 | All status and money-type fields are free-form `String`, with no CHECK constraint or enum in the database: `Sale.status`, `MoneyTransaction.type`/`category`, `Settlement.status`, `CreditTransaction.type`, `SaleCancellation.status` | `schema.prisma` model `Sale` L103, `MoneyTransaction` L317–318, `Settlement` L219, `CreditTransaction` L195 | **Confirmed defect (missing constraint)** |
| D2 | No dedup key on `MoneyTransaction`. `(referenceType, referenceId, category, type)` is not unique, so two concurrent settlements could each write an income row | model `MoneyTransaction` | **Confirmed** |
| D3 | `MoneyTransaction.referenceId` is a bare `Int` shared by Sale, Settlement, OwnerSettlement and CreditTransaction, so it cannot be a foreign key to any of them and nothing enforces that the referenced row exists | L323–324 | Risk (intentional polymorphism) |
| D4 | `Settlement.sale` and `OwnerSettlement.sale` cascade on delete. Database policy allows a sale delete to remove payment history; the service guards with `deletionBlocker`, but the database does not | L238, L351 | Needs improvement |
| D5 | `MoneyTransaction.createdBy` is never populated by any writer (no `createdBy:` assignment in services), so the audit column is always null | L326–330 | Confirmed |
| D6 | Denormalized cached totals: `OwnerSettlement.outstandingAmount`/`settledAmount`, `Sale.commissionAmount`/`ownerShareAmount`. Any path that misses an update leaves them stale | L343–345 | Needs improvement |
| D7 | No index on `MoneyTransaction.(referenceType, referenceId)` even though settlement lookups query by that pair | lookups in `settlements.service.ts` | Performance concern |
| D8 | Financial check scripts initialize the database and run against the live schema; one (`finalize-draft.mutation.check.ts`) creates a temporary trigger | `rubber-workers/finalize-draft.mutation.check.ts` | Risk (safe only on a throwaway DB) |

D1 is the most important: the database can be put into an impossible state (a settlement with `status = 'PAID'` is fine, but `status = 'paidd'` is equally accepted). Application code is the only guard.

## 4. Migrations

Eleven migrations (2026-09-08 → 2026-11-25). Most are additive. Two are not:

- `20261121120000_settlement_payment_status` — adds and backfills a status column.
- `20261125120000_verify_settlement_backfill_payment_shapes` — a stored procedure that checks the backfill with `SIGNAL` on violation.

The backfill verification procedure is a strong practice: the invariant is enforced at the only moment the data is changed. It has no rollback script, which is common for data migrations; recovery relies on the backup.

**Lesson:** data migrations need the same review as code. The check belongs alongside the backfill, not in a separate Jest file that may or may not be run.

## 5. Connection handling

`PrismaService` constructs the adapter with literal values:

```ts
new PrismaMariaDb({ host: 'localhost', port: 3306, user: 'root', password: '', database: 'agroledger', connectionLimit: 5 })
```

- **Confirmed defect for deployment:** the application ignores `DATABASE_URL` even though the Prisma CLI reads it from `prisma7.config.ts`. A deployed process connects to whatever local database exists with a passwordless root account.
- `connectionLimit: 5` is a small pool. Under concurrency, requests queue on the pool; line-level waits are not distinguishable from deadlocks.

**Learning connection:** [04 → Connection pooling](../../04-database-engineering/README.md#topics), [00 → Configuration management](../../00-engineering-foundations/README.md).

## 6. Data integrity assessment

The service layer applies checks that the schema does not:

- Gross = `totalWeightKg × pricePerKg`, computed in JavaScript at confirm time and recomputed in reports.
- Karet requires `Σ worker weight = total weight` at confirm; the comparison is `!==` on floating-point values from the database.
- Money is `Decimal` in the database but arithmetic happens in JavaScript `Number`, then is written back as a Decimal.

`Number` is IEEE-754 double precision: it represents amounts up to 2^53 exactly, so rupiah amounts are safe as integers. Once a division produces a fraction (`workerShare = gross / 2`, then minus kasbon), the stored value is the double's rounded decimal, and there is no explicit rounding step to two decimal places before storage. The database will accept it, but cents will drift if many such values are summed.

**Learning connection:** [04 → Relational algebra](../../04-database-engineering/README.md#topics), [01 → Type systems](../../01-programming-languages-and-runtimes/README.md#topics) (numeric representation), and the admonition in [04 Database Engineering](../../04-database-engineering/README.md) to prefer the database's numeric type and explicit rounding.

## 7. Assessment

| Aspect | Verdict |
|---|---|
| Normalization | Reasonable: money ledger and business objects are separate; caches are explicit |
| Constraints | Weak at the database level (D1), strong at the composite-key level |
| Migrations | Well organized; includes verification procedure; no rollback for data changes |
| Connection config | Defect for deployment (hardcoded credentials, small pool) |
| Query patterns | Fine for single-record work; the explorer loads the whole ledger into memory (see [transactions-and-concurrency.md](transactions-and-concurrency.md) §5) |
