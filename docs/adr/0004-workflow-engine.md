# 0004. Workflow engine: Temporal

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, [0002](0002-message-broker.md)

## Context

Several processes are long-running and span several services: tenant provisioning, prospect onboarding with approvals, auto-enrollment, plan renewal, and later invoicing and payments. They need retries, timeouts, and state that survives crashes.

## Decision

- **Engine:** **Temporal**, self-hosted, with its own PostgreSQL database in the shared cluster ([0008](0008-database.md)).
- **Where workflows live:** each workflow lives in the service that **owns the process**. That service runs its own Temporal worker with an official SDK (Go, Python or .NET).
- **C++ and Rust services** (`calc-engine-cpp`, `document-rust`, `audit-rust`, …) don't run workflows. Workflow activities call them over gRPC.
- **Kafka vs Temporal:**
  - **Kafka** announces facts that other services react to on their own (events).
  - **Temporal** coordinates a multi-step process with one owner (orchestration).
  - A workflow can be **started by** a Kafka event, and it publishes events through the owning service's outbox.
- **Namespaces:** one Temporal namespace per environment. Workflow IDs include the tenant, for example `auto-enroll/<tenant>/<plan>`.

## Consequences

- Temporal is another stateful system to run and monitor.
- Workflow code has to be deterministic. Each SDK's testing tools are used to check this.

## Alternatives considered

| Option | Why not |
|---|---|
| Sagas built from Kafka events only | Process state ends up spread across services and is hard to follow. |
| Camunda / Zeebe | BPMN modelling isn't needed, and it's heavier to run. |
