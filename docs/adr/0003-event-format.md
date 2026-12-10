# 0003. Event format: Protobuf in a CloudEvents envelope, with a schema registry

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, [0001](0001-api-style.md), [0002](0002-message-broker.md)

## Context

Events are consumed by services in several languages and must evolve without breaking consumers.

## Decision

- **Payloads** are Protobuf messages, defined in `contracts/proto/` alongside the gRPC contracts. Event messages are kept in a separate `events` package.
- **Envelope:** CloudEvents 1.0 attributes in Kafka headers (binary mode). Required attributes:
  - `id` (the event ID, a UUIDv7)
  - `source` (the producing service)
  - `type` (for example `company.created.v1`)
  - `time`
  - `subject` (the aggregate ID)
  - extensions: `tenantid`, `companyid` where they apply, `actorid` and `traceparent`
- **Schema registry:** **Apicurio Registry** (Apache 2.0).
  - Producers register their schemas.
  - The registry enforces `BACKWARD` compatibility.
  - `buf breaking` runs in CI as a second check.
- **Evolution:**
  - Fields are only ever added. Field numbers are never reused.
  - A breaking change means a new event type version (`.v2`), and the old one is published alongside it until every consumer has moved.
- **Sensitive data** (SSN, date of birth, salary) is never put in an event payload. Events carry IDs, and consumers fetch details through authorized APIs.

## Consequences

- Events and gRPC share one set of contracts, with one code-generation setup.
- Events aren't human-readable on the wire. Debugging tools need to decode them through the registry.

## Alternatives considered

| Option | Why not |
|---|---|
| JSON Schema | Readable, but larger messages and weaker evolution checks. It would also be a second contract system next to Protobuf. |
| Avro | A common Kafka choice, but it would be a second contract language next to the gRPC Protobuf. |
