# 0001. API style: REST externally, gRPC internally

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, [0003](0003-event-format.md)

## Context

Frontends and third parties need a simple, well-documented API. Services in five languages need fast, typed calls between them.

## Decision

- **External (through `gateway-go`):** REST with JSON, described with OpenAPI 3.1 in `contracts/openapi/`.
  - **Versioning:** the URL has a major version prefix (`/v1/...`). Changes within a version must be backwards-compatible.
  - **Errors:** RFC 9457 Problem Details (`application/problem+json`), with a stable `code` field.
  - **Lists:** cursor-based pagination, with consistent filter and sort parameters.
- **Internal (service to service):** gRPC with Protobuf. The contracts live in `contracts/proto/`, managed with `buf` (lint, breaking-change checks, code generation for every language).
- **Context:** every call carries the request ID, trace context, user and the home and acting contexts. REST uses headers; gRPC uses metadata.

## Consequences

- Each service that has a REST API publishes an OpenAPI file. CI checks it for breaking changes.
- The Protobuf contracts are shared by every language, so `buf` generates the code in CI.

## Alternatives considered

| Option | Why not |
|---|---|
| GraphQL externally | Adds a federation layer, and per-field authorization across many services gets complicated. REST is simpler for micro-frontends that each talk to their own area. |
| REST internally | No shared typed contracts, and slower. |
