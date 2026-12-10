# 0015. libs/python stack

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-004, [0001](0001-api-style.md), [0008](0008-database.md), [0011](0011-observability.md)

## Context

Every Flask service needs the same foundations: request context, database access with
tenant isolation, API conventions, logging and money handling. Building them once in a
shared, well-tested package keeps the services consistent.

## Decision

- **Python 3.14**, pinned with `.python-version`.
- **One uv workspace** for the whole repo: one `uv.lock`, one `.venv`. The library and every
  Flask service are workspace members.
- **Package:** distribution name `open-insurance-common`, import name `oi_common`, `src/`
  layout, built with `uv_build`, ships `py.typed`.
- **Versioning:** semantic versioning, starting at `0.1.0`. The version is written only in
  `libs/python/pyproject.toml`.
- **Public API:** only names listed in `__all__` (and documented in the README) are public.
  Everything else is internal and may change without notice.
- **Libraries, added in the task that first needs them:**

  | Purpose | Library | Why |
  |---|---|---|
  | Web framework | Flask 3 | Small and explicit; we add exactly the pieces we need |
  | Validation and schemas | Pydantic v2 | Typed models, fast validation, JSON Schema output for OpenAPI |
  | Database | SQLAlchemy 2 (2.0 style, typed) | Mature ORM with full typing support |
  | PostgreSQL driver | psycopg 3 | Current official driver, works well with `SET LOCAL` |
  | Migrations | Alembic | Standard migration tool for SQLAlchemy |
  | Logging | structlog | Structured JSON logs that carry context (tenant, request ID) |

- **Tooling:** ruff (lint + format), mypy in strict mode, pytest, run through pre-commit.
  Integration tests use testcontainers with a real PostgreSQL.

## Consequences

- Services depend on the library through the workspace (`{ workspace = true }`), so changes
  are picked up immediately during development.
- Strict typing makes changes slower to write but safer for five services that depend on it.

## Alternatives considered

| Option | Why not |
|---|---|
| FastAPI | Async-first, and the project chose Flask |
| Poetry / pip-tools | uv is faster and supports workspaces natively |
| Copying shared code into each service | Drift between services, fixes applied N times |
