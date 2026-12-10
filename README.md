# Open Insurance

An open-source, multi-tenant SaaS platform for corporate (employee benefits) insurance administration.

> **Status:** early development. Nothing is runnable yet. See [TASKS.md](TASKS.md) for the plan and progress.

## What it does

- **Tenants** are fully separate entities, each with its own domain, settings and data.
- Inside a tenant there are **agencies** (with parent/child hierarchies), **vendors** (carriers and service providers) and **companies** (employers). Each has its own users.
- Users can be granted **cross-tenant access** to specific resources. A user always sees **their own organization's branding**, whichever tenant's data they are working on.
- Business capabilities, built up over time:
  - product catalog, vendor products, tiers and rates, templates
  - proposals, including sharing across tenants
  - members, dependents and census imports
  - company and member enrollments, open enrollment, auto-enrollment
  - commissions
  - invoicing, ACH payments and reconciliation
  - SFTP file exchange with vendors and banks
  - documents, regulatory and operational reports, and an audit log

## Architecture

Microservices on the backend, micro-frontends on the frontend.

| Area | Language | Services |
|---|---|---|
| Platform | Go | `gateway`, `identity`, `authz`, `approval`, `tenant`, `notification` |
| Core business | Python (Flask) | `organization`, `reference-data`, `catalog`, `proposal`, `member`, `enrollment`, `reporting` |
| Calculation | C++ | `calc-engine` (premiums, auto-enrollment optimization, product rules) |
| Money | C# (.NET) | `commission`, `billing`, `payment` |
| Data and integrity | Rust | `file-exchange`, `document`, `audit`, `data-import` |
| UI | TypeScript | Two shells (staff portal, member portal) loading micro-frontends |

How the services work together:

- **Synchronous calls** between services use gRPC. **Events** go through Kafka. **Long-running workflows** run on Temporal.
- **Platform-wide technical decisions** are recorded in [docs/adr](docs/adr/README.md).
- **Each service owns its own PostgreSQL database.** Tenant isolation is enforced with row-level security.
- **Every request carries two contexts.** The *home* context (the user's own organization) drives branding. The *acting* context (the tenant and organization whose data is being accessed) drives authorization.

## Repository layout

```
contracts/   Shared API and event contracts (proto, events, openapi)
libs/        Shared libraries, one per language
services/    Backend microservices, named <service>-<language>
frontends/   shells/, mfes/ (micro-frontends) and packages/ (design system, branding, SDK)
deploy/      Docker Compose for local development, Helm charts
docs/        Architecture decision records (adr/) and domain model (domain/)
tools/       Developer scripts
```

## Contributing

Work is tracked task by task in [TASKS.md](TASKS.md).

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
