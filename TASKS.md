# Tasks

Work through these one at a time, in order. Each task ends with a review before it's ticked off.

**Status:** `[ ]` to do · `[~]` in progress · `[x]` done

The order follows the business flow in [docs/domain/core-model.md](docs/domain/core-model.md): tenants → organizations → employees → products → templates → proposals → plans → enrollment. Billing comes after these are finished.

---

## Stack decision (ADR) checklist

**Every service starts with a stack decision.** Record it as `docs/adr/NNNN-<service>-stack.md`, using the template from T-002.

Each one must cover:

- **Database:** engine and why; one database or schema per service; tenant isolation approach (RLS or other); expected data volume.
- **Framework and main libraries:** HTTP and gRPC framework, ORM or database driver, validation.
- **Migrations:** the tool, and how migrations run on deploy.
- **Messaging:** the events it publishes and consumes, and the client library.
- **Workflows:** whether it runs Temporal workers, and for what.
- **Caching:** whether it needs Redis, what it caches, and how entries are invalidated.
- **Testing:** unit, integration (with a real database) and contract tests.
- **Observability:** logging, tracing and metrics libraries.
- **Security:** sensitive fields, encryption, secrets.

---

## Phase 0 — Foundations

### [~] T-001 · Core domain model

Draft v2 written: [docs/domain/core-model.md](docs/domain/core-model.md).

- [x] Round 1 open questions answered
- [ ] Answer the round 2 open questions in §8
- [ ] Review the draft and mark the status *Agreed*

### [ ] T-002 · Cross-cutting stack decisions

- Create an ADR template at `docs/adr/0000-template.md`.
- Write one ADR for each of these platform-wide choices:
  - **API style:** REST externally, gRPC internally, versioning, error format
  - **Message broker:** NATS JetStream, RabbitMQ or Kafka
  - **Workflow engine:** Temporal or an alternative
  - **Identity provider:** Keycloak, Zitadel or build our own
  - **Authorization engine:** OpenFGA, SpiceDB or build our own
  - **Default database:** PostgreSQL version, one database per service
  - **Object storage, secrets management and observability stack**
  - **ID format:** UUIDv7

### [ ] T-003 · Local development environment

- Set up `deploy/compose/` with Postgres, plus whatever infrastructure T-002 chose.
- Configure the Python tooling at the repo level: Python 3.12+, `uv`, `ruff`, `mypy`, `pytest`.
- Add `.editorconfig` and pre-commit hooks.

**Done when:** a fresh clone can start the infrastructure and run the linters and tests with one command each.

### [ ] T-004 · `libs/python` — stack ADR and package skeleton

### [ ] T-005 · `libs/python` — request context

Parse the user, home context and acting context from headers into a typed object. Reject requests that don't have them.

### [ ] T-006 · `libs/python` — database, RLS and base model

- Set `SET LOCAL app.tenant_id` for each transaction.
- Base model with UUIDv7 `id`, `tenant_id`, timestamps and soft delete.

**Done when:** a test shows a query with no tenant set returns nothing.

### [ ] T-007 · `libs/python` — API conventions

Error format, pagination, filtering, structured logging, `Decimal` money type, and the outbox pattern.

---

## Phase 1 — Organizations (`services/organization-flask`)

Agencies, vendors and companies are platform-level registries, linked to tenants.

Until `tenant-go` exists (Phase 2), refer to tenants by ID only.

- [ ] **T-008** Stack ADR
- [ ] **T-009** Service skeleton: app factory, config, `/health`, Dockerfile
- [ ] **T-010** Migrations and isolation policies: tenant RLS for link rows, platform-only writes for registries
- [ ] **T-011** Agencies: CRUD, hierarchy of any depth with cycle protection, and a query for all sub-agencies below an agency
- [ ] **T-012** Tenant ↔ agency assignment
- [ ] **T-013** Vendors: CRUD, plus tenant ↔ vendor assignment
- [ ] **T-014** Companies: platform registry with a unique tax ID, plus tenant ↔ company links
- [ ] **T-015** Company ↔ agency relationships within a tenant, with several agencies per company
- [ ] **T-016** Create a company from a prospect when a proposal is accepted. Handle a matching tax ID without revealing other tenants.
- [ ] **T-017** Branding for agencies, companies and vendors
- [ ] **T-018** Visibility rules from core-model §6.3: sub-agency roll-up, agencies never see each other, only the company sees across tenants
- [ ] **T-019** Isolation tests: across tenants, across agencies, and sub-agency ↔ parent. These must stay green in CI from now on.
- [ ] **T-020** Publish events through the outbox: `agency.assigned_to_tenant`, `vendor.assigned_to_tenant`, `company.created`, `company.linked_to_tenant`, `company.agency_linked`

## Phase 2 — Platform (Go)

### `services/tenant-go`

- [ ] **T-021** Stack ADR
- [ ] **T-022** Tenants: CRUD, statuses, domains and settings
- [ ] **T-023** Tenant branding, plus branding lookup by host before login
- [ ] **T-024** Tenant provisioning saga, triggered by `tenant.created`

### `services/identity-go`

- [ ] **T-025** Stack ADR, including the identity provider integration
- [ ] **T-026** Users and memberships, including the home flag
- [ ] **T-027** Invitations for associates, employees and prospect contacts (secure signing link)
- [ ] **T-028** Switching the acting context (tenant switcher for agency, vendor, company and employee users) and issuing tokens
- [ ] **T-029** `GET /me/context`, with branding resolved as in core-model §7

### `services/authz-go`

- [ ] **T-030** Stack ADR, including the authorization engine
- [ ] **T-031** Permission list and predefined roles
- [ ] **T-032** Custom roles per tenant, which can never exceed the creator's own permissions
- [ ] **T-033** Scoped permission checks over gRPC, including sub-agency roll-up
- [ ] **T-034** Cross-tenant grants, with an audit hook

### `services/gateway-go`

- [ ] **T-035** Stack ADR
- [ ] **T-036** Routing, resolving the tenant from the host, and verifying JWTs
- [ ] **T-037** Context header injection and per-tenant rate limits

## Phase 3 — Frontend foundation

- [ ] **T-038** Stack ADR: framework, Module Federation tooling, state, testing
- [ ] **T-039** The `design-system`, `branding` and `sdk` packages
- [ ] **T-040** `shell-portal`: login, layout, tenant/context switcher, loading micro-frontends, applying branding
- [ ] **T-041** `mfe-platform-admin`: tenants, agencies, vendors, companies and assignments
- [ ] **T-042** `mfe-organizations`: agencies, sub-agencies and companies, for tenant and agency users
- [ ] **T-043** `mfe-access`: associates, roles, custom roles and grants

## Phase 4 — Employees (`services/member-flask`)

- [ ] **T-044** Stack ADR, including encryption of personal data and company-scoped isolation
- [ ] **T-045** Employees: CRUD, employment status, eligibility facts (age, state, tobacco) and eligibility dates
- [ ] **T-046** Dependents
- [ ] **T-047** Census file import, with validation and an error report
- [ ] **T-048** Tenant and agency access to employees, as decided in core-model §8 Q2–Q3
- [ ] **T-049** Invite employees to the member portal (with `identity-go`)
- [ ] **T-050** Publish events: `employee.created`, `employee.eligibility_changed`, `employee.terminated`
- [ ] **T-051** `mfe-members`

## Phase 5 — Products (`services/reference-data-flask`, `services/catalog-flask`)

- [ ] **T-052** `reference-data-flask` stack ADR
- [ ] **T-053** Reference data: countries, states and industry codes
- [ ] **T-054** `catalog-flask` stack ADR, including how overrides and rules are stored
- [ ] **T-055** Product classes, product types and specification definitions
- [ ] **T-056** Coverage tiers and rate buckets, with display flags
- [ ] **T-057** Products: details, specification values, media links and eligibility
- [ ] **T-058** Product groups (variants) and add-ons
- [ ] **T-059** Product rules: storage, and the initial rule types from core-model §4.4
- [ ] **T-060** Vendor products: platform overrides, and rates per tier, age band and state made up of buckets
- [ ] **T-061** Override policy: per-field and per-bucket locks and limits, plus effective-value calculation. Decide exactly which fields are overridable.
- [ ] **T-062** `mfe-catalog`: catalog setup, products and vendor products

## Phase 6 — Templates (`services/catalog-flask`)

- [ ] **T-063** Templates and template items, with tenant overrides that only tighten the policy
- [ ] **T-064** Validate templates against product rules and re-check them on `vendor_product.updated`
- [ ] **T-065** Assign templates to agencies, inherited by sub-agencies, and publish `template.assigned`
- [ ] **T-066** Template screens in `mfe-catalog`

## Phase 7 — Proposals

- [ ] **T-067** `calc-engine-cpp` stack ADR
- [ ] **T-068** `calc-engine-cpp`: rate calculation (summing buckets, resolving the effective value through the override layers)
- [ ] **T-069** `calc-engine-cpp`: product rule evaluation over gRPC
- [ ] **T-070** `proposal-flask` stack ADR
- [ ] **T-071** Create proposals from assigned templates (own or a parent's), with a snapshot and versioning
- [ ] **T-072** Agency overrides: editable rate buckets within limits, and add-on selection
- [ ] **T-073** Contribution rules and premium quote
- [ ] **T-074** Prospect proposals: collect onboarding data, and sign through a secure link
- [ ] **T-075** Send → view → accept a selection (product rules checked) with signature / reject / request a revision
- [ ] **T-076** Expiry, withdrawal, withdrawal after signing (rules from core-model §8 Q1), and lifecycle rules
- [ ] **T-077** Visibility: agencies see only their own (and their sub-agencies') proposals; the company sees all of them
- [ ] **T-078** `document-rust` stack ADR
- [ ] **T-079** `document-rust`: storage and proposal PDFs
- [ ] **T-080** `notification-go` stack ADR, plus emails for proposal events
- [ ] **T-081** `mfe-proposals`: proposal builder, company review and acceptance

## Phase 8 — Plans and enrollment (`services/enrollment-flask`)

- [ ] **T-082** Stack ADR
- [ ] **T-083** Create a plan from `proposal.accepted`: snapshot of the accepted items, agency of record
- [ ] **T-084** Cancel the plan on `proposal.withdrawn_after_signing`
- [ ] **T-085** Eligibility rules, contribution rules and pay frequencies
- [ ] **T-086** Enrollment windows: initial, open and special
- [ ] **T-087** Employee self-enrollment: elections, tiers, dependents, add-ons, waivers, resolving the product group variant
- [ ] **T-088** Per-paycheck employee and employer cost from `calc-engine-cpp`
- [ ] **T-089** Company admin enrolling on behalf of an employee
- [ ] **T-090** `calc-engine-cpp`: auto-enrollment optimizer (budget, priority, product rules)
- [ ] **T-091** Auto-enrollment workflow: runs when setup is complete and on `employee.created` / `employee.eligibility_changed`; never overrides an employee's own choices
- [ ] **T-092** Employee changes to elections (superseding enrollments), using the timing rules from core-model §8 Q5
- [ ] **T-093** Rule to stop an employee enrolling in conflicting plans (core-model §8 Q8)
- [ ] **T-094** Terminations, and what happens to enrollments when an employee is terminated
- [ ] **T-095** Plan renewal: renew the plan, or link a new proposal
- [ ] **T-096** `shell-member` and `mfe-self-enrollment`
- [ ] **T-097** `mfe-enrollments`, for company and agency users

## Phase 9 — Billing and money

*To be designed once Phases 1–8 are finished:* commissions (`commission-csharp`), invoicing (`billing-csharp`), and ACH and payments (`payment-csharp`). Each will start with a domain model update and a stack ADR.

## Phase 10 — Integrations and operations

Each item starts with a stack ADR.

- [ ] **T-098** `audit-rust`: hash-chained audit log, including cross-tenant access records
- [ ] **T-099** `file-exchange-rust`: SFTP feeds with vendors
- [ ] **T-100** `data-import-rust`: mapping-driven data import for products, organizations and census
- [ ] **T-101** `reporting-flask`: enrollment and census reports (regulatory reports come later, with billing)
- [ ] **T-102** Observability: OpenTelemetry, logs and metrics
- [ ] **T-103** CI that builds only what changed, plus Helm charts
