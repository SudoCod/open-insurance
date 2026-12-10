# 0002. Message broker: Apache Kafka

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, [0003](0003-event-format.md), [0004](0004-workflow-engine.md)

## Context

Services publish domain events (core-model §5.7) that others react to, for example auto-enrollment on `employee.created`. Events need to be durable, ordered per business entity, and replayable when a new service or projection is added.

## Decision

- **Broker:** Apache Kafka in KRaft mode (no ZooKeeper). In Kubernetes it's run by the **Strimzi** operator; locally it's a single node in Docker Compose.
- **Topics:** one per producing service and aggregate, named `<service>.<aggregate>.v<n>`, for example `organization.company.v1`.
- **Message key:** the aggregate's ID, so events for one entity stay in order. The tenant or company ID goes in the event envelope.
- **Publishing:** always through a **transactional outbox** in the producing service's database, relayed to Kafka. There are no direct "write to the database, then publish" code paths.
- **Consuming:** consumers are **idempotent**: they deduplicate by event ID and track what they've processed in their own database.
- **Retries:** a retry topic and a dead-letter topic per consumer group.

## Consequences

- Kafka is heavier to run than lighter brokers. Strimzi and a single local node keep that manageable.
- Event replay lets new services rebuild their read models from history.

## Alternatives considered

| Option | Why not |
|---|---|
| NATS JetStream | Lighter, but less ecosystem for replay, schema registry and connectors. |
| RabbitMQ | Not designed for long retention and replay. |
| Redpanda | Kafka-compatible, but the source-available license is less permissive than Apache 2.0. |
