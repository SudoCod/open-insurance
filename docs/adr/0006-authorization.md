# 0006. Authorization: our own rule engine in authz-go

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, core-model §6, [0007](0007-expression-language.md)

## Context

The permission model needs:

- user, group and role subjects;
- allow and deny, with deny winning;
- scopes, including sub-agency roll-up and specific resources;
- conditions, field-level rules and priorities;
- tenant modules and cross-tenant rules.

No off-the-shelf engine fits all of this without a large layer on top.

## Decision

- **`authz-go` implements the rule model in core-model §6 itself.**
- **Rules** are stored in authz-go's PostgreSQL database.
- **Decisions** are served over gRPC (`Check`, `BatchCheck`, `ListScope`).
- **The decision result** contains allow or deny, the **scope filter** (typed sets of allowed and denied IDs, plus which scope applies) and the **field rules**. Services apply the scope filter in their database queries.
- **Conditions** are evaluated with CEL ([0007](0007-expression-language.md)).
- **Organization relationships** (agency hierarchy, tenant assignments, company links) are copied from `organization-flask` events into authz-go's own read model, so scopes resolve without calling other services.
- **Caching:** decisions and resolved scopes are cached in Valkey per user and context. The cache is invalidated by rule-change and relationship-change events.
- **Tests:** a decision test suite covers deny precedence, subject precedence, priority, scopes, conditions and field rules.

## Consequences

- We own correctness and performance. The decision test suite and audit logging are mandatory.
- Services must apply the scope filter in their queries. `libs/python` and the other language libraries provide helpers for this.

## Alternatives considered

| Option | Why not |
|---|---|
| OpenFGA / SpiceDB underneath | Good for relationships, but deny precedence, conditions and field rules would still need our own layer. That means two systems to keep consistent. |
| Cerbos / OPA underneath | Policies are code files, while ours are data that tenants manage at runtime. |
