# Architecture Decision Records

Each significant decision is recorded as an ADR. Copy [0000-template.md](0000-template.md) to start a new one.

Service stack ADRs are named `NNNN-<service>-stack.md`.

## Platform-wide decisions (T-002)

| ADR | Decision |
|---|---|
| [0001](0001-api-style.md) | REST + OpenAPI externally, gRPC + Protobuf internally |
| [0002](0002-message-broker.md) | Apache Kafka (KRaft, Strimzi), transactional outbox |
| [0003](0003-event-format.md) | Protobuf events in a CloudEvents envelope, Apicurio schema registry |
| [0004](0004-workflow-engine.md) | Temporal |
| [0005](0005-identity.md) | Identity built in-house: password + MFA, email code, passkeys, corporate SSO; identity-go is the OIDC provider |
| [0006](0006-authorization.md) | Our own rule engine in authz-go |
| [0007](0007-expression-language.md) | CEL for product rules and permission conditions |
| [0008](0008-database.md) | PostgreSQL: one cluster, one database per service, row-level security |
| [0009](0009-object-storage.md) | S3-compatible object storage |
| [0010](0010-secrets.md) | OpenBao for secrets and field encryption |
| [0011](0011-observability.md) | OpenTelemetry + Grafana, Loki, Prometheus, Tempo |
| [0012](0012-cache.md) | Valkey |
| [0013](0013-hosting.md) | Kubernetes, cloud-neutral, Helm + operators |
| [0014](0014-ids.md) | UUIDv7 |
| [0015](0015-libs-python-stack.md) | libs/python: Python 3.14, uv workspace, Flask 3, Pydantic v2, SQLAlchemy 2, psycopg 3, Alembic, structlog |
