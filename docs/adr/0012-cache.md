# 0012. Cache and short-lived state: Valkey

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, [0005](0005-identity.md), [0006](0006-authorization.md)

## Context

Several things need fast, shared, short-lived storage: permission decisions and resolved scopes, sessions and one-time codes, rate limits, and idempotency keys.

## Decision

- **Engine:** **Valkey**, the BSD-licensed Redis fork that speaks the same protocol, so standard Redis clients work.
- **A cache, not a source of truth:** losing it only costs performance, or forces users to log in again. It is never the system of record.
- **Keys** are prefixed by service and tenant, for example `authz:t:<tenant>:u:<user>:...`. Every key has a TTL.
- **Invalidation** is driven by Kafka events, for example when a rule or relationship changes.
- **Separation:** separate logical databases or instances for caching and for security-relevant state (sessions, one-time codes, rate limits), so evicting cache entries can't affect security.

## Consequences

- Another stateful component to run. A single instance is enough locally, and replication is used in production.

## Alternatives considered

| Option | Why not |
|---|---|
| Redis | The license changed. Valkey is the open-source continuation. |
| No shared cache | Rate limits and sessions across service replicas would need the database, which is slower and puts more load on it. |
