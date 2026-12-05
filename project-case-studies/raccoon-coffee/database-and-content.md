# Raccoon Coffee — Database and Content

> Back to [case study](README.md). Evidence: `backend/prisma/schema.prisma`, `prisma/migrations/`, `src/{products,photos,stories,site-images,branches}`. Read 2026-12-05.

## 1. Schema shape

MySQL, six migrations. Entities:

```text
Admin ─┬─ photoUpload.reviewedBy
Branch ─┬─ product
        ├─ story
        ├─ event
        └─ photoUpload

ProductCategory ─ product (Restrict)
SiteImage (sectionKey, slotKey, displayOrder)
```

All primary keys are `uuid()` stored as `Char(36)`. Enum types are Prisma enums (`ProductStatus`, `ContentStatus`, `PhotoStatus`), which MySQL stores as `ENUM` — so illegal status values are rejected by the database, unlike AgroLedger's free strings. There are **no `onDelete` actions in `schema.prisma`**; the actual FK actions are in migration SQL (see finding 1).

## 2. Strengths

| Strength | Evidence |
|---|---|
| UUID primary keys | every `@id @default(uuid()) @db.Char(36)` |
| Read-path indexes | `Product @@index([categoryId],[branchId],[status],[displayOrder],[isVisible])`; `PhotoUpload @@index([branchId],[status],[createdAt],[reviewedByAdminId])`; `Story`/`Event` by `branchId`,`status`,date |
| Branch as optional filter | `branchId String?` on content, so site-wide content and branch content share one table |
| Unique per-entity natural keys | e.g. `SiteImage @@index([sectionKey, slotKey])` to identify a slot |
| Unknown DB objects documented | schema comment notes MySQL generated columns and `COLLATE "C"`-like rules that Prisma cannot express (`SiteImage` comment) |

## 3. Findings

| # | Finding | Evidence | Classification |
|---|---|---|---|
| 1 | **FK actions exist only in migration SQL, not `schema.prisma`.** Product category `RESTRICT`; branch FKs and `photo_upload.reviewed_by_admin_id` are `SET NULL`. Prisma relation-mode deletes have no matching DB action in the schema, so `prisma migrate`/`db push` can drift from the migration. | migration SQL | Risk |
| 1b | **`site_image.single_slot_key` is a generated column + unique index that exists only in migration `20261015000000_add_site_image`.** Uniqueness of a single slot depends on an object Prisma cannot see; the schema comments warn against `migrate dev`/`db push`. `upsertSingleSlot` and display-order computation are not transactional, so they rely on this invisible index and `nextDisplayOrder` can collide under concurrency. | schema comment, `site-images` service | Risk requiring testing |
| 2 | `PhotoUpload.status` is an enum, but `moderatePhoto` sets any of `APPROVED`/`REJECTED` on any current state; an `APPROVED` photo can be flipped to `REJECTED` (no transition rule) | `photos.service.ts` `moderatePhoto` | Needs improvement |
| 3 | **`Product.update` skips `ParseUUIDPipe`** deliberately because seed IDs are slugs (`p-…`). The comment acknowledges it. `update` therefore accepts any string id. Not a security bug (Prisma parameterizes) but the ID format is inconsistent | `products.controller.ts` L47–50 | Maintainability |
| 4 | `PhotoUpload.fileSize BigInt?` serialized as string to the client (`fileSize: photo.fileSize?.toString()`); correct because JS `number` loses precision above 2^53 | `photos.service.ts` L76 | Verified (correct handling) |
| 5 | No pagination cap stated in the schema; `FindProductsQueryDto` governs. Not inspected for a max `take`. | — | Unknown |

## 4. Content workflows

### Photo wall moderation
`POST /photos/upload` (public, throttled 5/min, magic-byte validated) → `createPendingUpload` stores the row `PENDING` → admin `GET /photos/pending` lists with `JwtAuthGuard` → `PATCH /photos/:id/approve|reject` sets status and `reviewedByAdminId`/`reviewedAt`.

- Public list is filtered: `findApproved` queries `where: { status: 'APPROVED' }`. Verified.
- **`GET /photos/uploads/:filename` serves any file matching the filename pattern without checking `PhotoUpload.status`.** `createPendingUpload` returns `imageUrl = /api/photos/uploads/<file>` (L114) to the uploader, and admin lists return pending rows with the same URL. A visitor could learn a pending URL only from the upload response they themselves received; nothing public ever lists a pending image. **Impact:** if a pending URL leaks outside the uploader, the image is publicly readable before moderation — a moderation-bypass in the strict sense, not a data leak of others' files. **Classification:** risk; fix by checking status in the serve handler or storing pending images outside the public directory.

### Product / branch / story / site-image CRUD
Public reads (`GET`), guarded writes (`POST`/`PATCH`/`DELETE`). Images share one upload pipeline. `SiteImage` is a slot-based config table (section → slot → order), which fits the site's editorial model.

## 5. Assessment

| Aspect | Verdict |
|---|---|
| ID strategy | Verified (UUID; one slug exception documented) |
| Enum integrity | Verified (database enums) |
| Indexing | Verified on read paths |
| Transition rules | Needs improvement (photo moderation has no state machine) |
| FK delete semantics | Risk (verify in migration) |
