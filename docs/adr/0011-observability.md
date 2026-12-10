# 0011. Observability: OpenTelemetry with the Grafana stack

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, T-108

## Context

A request passes through the gateway, several services, Kafka and Temporal, in five languages. Debugging needs connected traces, logs and metrics, filterable by tenant.

## Decision

- **Instrumentation:** the **OpenTelemetry** SDK in every service, for traces, metrics and logs. Trace context is propagated over HTTP, gRPC, Kafka headers and Temporal.
- **Collection:** an OpenTelemetry Collector receives everything and sends it on to the backends.
- **Backends:** Grafana, with **Loki** (logs), **Prometheus** (metrics; Mimir later if needed) and **Tempo** (traces).
- **Logs:** structured JSON, with `trace_id`, `span_id`, `request_id`, `service` and `tenant_id`. The user ID appears only where it's needed. **Sensitive personal data is never logged.** Logging libraries redact known sensitive fields.
- **Standard metrics:** request rate, errors and latency (RED) per endpoint, Kafka consumer lag, Temporal workflow failures, and database pool usage.
- **Local development:** a single all-in-one Grafana image (LGTM) in Docker Compose.

## Consequences

- Every service has the same observability setup, provided by its language's shared library.
- Alerting rules and dashboards are kept in the repo under `deploy/`.

## Alternatives considered

| Option | Why not |
|---|---|
| A commercial hosted vendor | Cost and lock-in. OpenTelemetry keeps this open as a later option. |
| ELK + Jaeger | Heavier to run, and not one integrated stack. |
