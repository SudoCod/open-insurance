# 0008. Database: PostgreSQL, one database per service in a shared cluster

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, core-model §9

## Context

Services need relational integrity, exact money types, flexible fields for some data, and strong tenant isolation.

## Decision

- **Default engine:** **PostgreSQL**, the latest supported major version at the time of setup. A service can choose a different store only by justifying it in its stack ADR.
- **Layout:** one PostgreSQL cluster per environment, with **a separate database and database user for each service**. A service's user can only access its own database. A busy service can later be moved to its own cluster without code changes.
- **Isolation:**
  - Tenant-scoped tables use **row-level security** keyed on a per-transaction setting (`app.tenant_id`). The service connects as a role that doesn't own the tables, so the policies always apply.
  - Company-owned tables use the same approach with `app.company_id`.
- **Types:**
  - `NUMERIC` for money (never floats);
  - `uuid` for IDs, generated as UUIDv7 ([0014](0014-ids.md));
  - `timestamptz` for times, stored in UTC;
  - `jsonb` only for genuinely flexible data, such as attribute values or rule builder models.
- **Migrations:** each service owns its migrations (with its language's standard tool). They run as a separate step before the new version starts. Destructive changes follow expand → migrate → contract.
- **Kubernetes:** run by the **CloudNativePG** operator, with continuous backups to S3-compatible storage ([0009](0009-object-storage.md)) and point-in-time recovery.
- **Connection pooling:** PgBouncer in transaction mode. Because of this, the tenant setting always uses `SET LOCAL` inside a transaction.

## Consequences

- No joins across services. Data from other services comes through APIs or local copies built from events.
- Every service has to test that its row-level security can't be bypassed (the isolation test suites in TASKS.md).

## Alternatives considered

| Option | Why not |
|---|---|
| MongoDB | No row-level security or exact decimals at the database level, so isolation would depend entirely on application code. |
| A cluster per service | Highest isolation, but too much cost and operations at this stage. |
| One database with a schema per service | Weaker boundaries, and harder to split later. |
