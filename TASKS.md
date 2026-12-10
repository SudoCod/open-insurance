# Tasks

Work through these one at a time, in order. Each task ends with a review before it's ticked off.

**Status:** `[ ]` to do · `[~]` in progress · `[x]` done

The order follows the business flow in [docs/domain/core-model.md](docs/domain/core-model.md): organizations → platform → employees → products → templates → proposals → plans → enrollment. Billing comes after these are finished.

**Database structures are designed per service, in its stack ADR.** We discuss each one before it's built; the domain model is conceptual only.

---

## Stack decision (ADR) checklist

**Every service starts with a stack decision.** Record it as `docs/adr/NNNN-<service>-stack.md`, using the template from T-002.

Each one must cover:

- **Database:** engine and why; the schema design (discussed and agreed first); tenant and company isolation; expected data volume.
- **Framework and main libraries:** HTTP and gRPC framework, ORM or database driver, validation.
- **Migrations:** the tool, and how migrations run on deploy.
- **Messaging:** the events it publishes and consumes, and the client library.
- **Workflows:** whether it runs Temporal workers, and for what.
- **Caching:** whether it needs Redis, what it caches, and how entries are invalidated.
- **Authorization:** the resource types and actions it registers, and how it applies scope filters and field rules.
- **Testing:** unit, integration (with a real database) and contract tests.
- **Observability:** logging, tracing and metrics libraries.
- **Security:** sensitive fields, encryption, secrets.

---

## Phase 0 — Foundations

### [~] T-001 · Core domain model

Draft v3 written: [docs/domain/core-model.md](docs/domain/core-model.md).

- [x] Round 1 questions answered
- [x] Round 2 questions answered (organizations and access)
- [x] Round 3 questions answered (product structure)
- [x] Round 4 questions answered
- [ ] Review the draft and mark the status *Agreed*

### [ ] T-002 · Cross-cutting stack decisions

- Create an ADR template at `docs/adr/0000-template.md`.
- Write one ADR for each of these platform-wide choices:
  - **API style:** REST externally, gRPC internally, versioning, error format
  - **Message broker:** NATS JetStream, RabbitMQ or Kafka
  - **Workflow engine:** Temporal or an alternative
  - **Identity provider:** Keycloak, Zitadel or build our own
  - **Authorization:** build our own rule engine (core-model §6) or use OpenFGA / SpiceDB / Cerbos underneath
  - **Expression language** for product rules and permission conditions (CEL or an alternative), used the same way in Go, C++ and Python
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

Parse the user, home context, acting context and authorization result (scope filters, field rules) from headers into a typed object. Reject requests that don't have them.

### [ ] T-006 · `libs/python` — database, isolation and base model

- Tenant isolation through row-level security, and company isolation for company-owned records.
- Base model with UUIDv7 `id`, timestamps and soft delete.

**Done when:** a test shows a query with no tenant set returns nothing.

### [ ] T-007 · `libs/python` — API conventions

- Error format, pagination and filtering.
- Applying scope filters and field rules (masking, hiding).
- Structured logging, an exact-decimal money type, and the outbox pattern.

---

## Phase 1 — Organizations (`services/organization-flask`)

Agencies, vendors and companies are platform-level registries, linked to tenants.

Until `tenant-go` exists (Phase 2), refer to tenants by ID only.

- [ ] **T-008** Stack ADR, including the schema discussion
- [ ] **T-009** Service skeleton: app factory, config, `/health`, Dockerfile
- [ ] **T-010** Migrations and isolation policies
- [ ] **T-011** Agencies: CRUD, hierarchy of any depth with cycle protection, and a query for all sub-agencies below an agency
- [ ] **T-012** Tenant ↔ agency assignment, inherited by sub-agencies (and removed with the parent)
- [ ] **T-013** Vendors: CRUD, plus tenant ↔ vendor assignment
- [ ] **T-014** Companies: platform registry with a unique tax ID, plus tenant ↔ company links
- [ ] **T-015** Company ↔ agency relationships within a tenant, with several agencies per company
- [ ] **T-016** Create a company from a prospect when a proposal is accepted. If the tax ID already exists, the company confirms and a platform admin approves, without revealing other tenants.
- [ ] **T-017** Branding for agencies, companies and vendors
- [ ] **T-018** Register resource types and actions with `authz-go`, and apply its scope filters (sub-agency roll-up, no cross-agency or cross-tenant leaks)
- [ ] **T-019** Isolation tests: across tenants, across agencies, and sub-agency ↔ parent. These must stay green in CI from now on.
- [ ] **T-020** Publish events through the outbox: `agency.assigned_to_tenant`, `vendor.assigned_to_tenant`, `company.created`, `company.linked_to_tenant`, `company.agency_linked`

## Phase 2 — Platform (Go)

### `services/tenant-go`

- [ ] **T-021** Stack ADR
- [ ] **T-022** Tenants: CRUD, statuses, domains, settings and enabled modules
- [ ] **T-023** Tenant branding, plus branding lookup by host before login
- [ ] **T-024** Tenant provisioning saga, triggered by `tenant.created`

### `services/identity-go`

- [ ] **T-025** Stack ADR, including the identity provider integration
- [ ] **T-026** Users and memberships, including the home flag
- [ ] **T-027** Invitations for associates, employees and prospect contacts (secure signing link)
- [ ] **T-028** Switching the acting context, and issuing tokens
- [ ] **T-029** `GET /me/context`, with branding resolved as in core-model §8

### `services/authz-go`

- [ ] **T-030** Stack ADR, including the rule storage design and caching
- [ ] **T-031** Registry of resource types and actions, including business actions such as `proposal.withdraw_signed`
- [ ] **T-032** Permission rules: subject (user / group / role), effect, scope, priority
- [ ] **T-033** Conditions (expressions) and field rules (hidden / masked / read-only)
- [ ] **T-034** Decision API over gRPC: deny wins, user > group > role, returns scope filters and field rules
- [ ] **T-035** Groups, predefined roles and custom roles, which can never exceed the creator's own permissions
- [ ] **T-036** Cross-tenant rules, and auditing of rule changes and cross-tenant access
- [ ] **T-037** Decision tests: deny overrides, priority, typed scope sets, conditions, sub-agency scope

### `services/approval-go`

- [ ] **T-038** Stack ADR
- [ ] **T-039** Approval requests: configurable action types, pending / approved / rejected / expired, `approval.requested` and `approval.decided` events

### `services/gateway-go`

- [ ] **T-040** Stack ADR
- [ ] **T-041** Routing, resolving the tenant from the host, and verifying JWTs
- [ ] **T-042** Authorization check through `authz-go`, context header injection and per-tenant rate limits

## Phase 3 — Frontend foundation

- [ ] **T-043** Stack ADR: framework, Module Federation tooling, state, testing
- [ ] **T-044** The `design-system`, `branding` and `sdk` packages
- [ ] **T-045** `shell-portal`: login, layout, tenant/context switcher, loading micro-frontends, applying branding, permission-aware navigation
- [ ] **T-046** `mfe-platform-admin`: tenants, agencies, vendors, companies, assignments and the approvals queue
- [ ] **T-047** `mfe-organizations`: agencies, sub-agencies and companies, for tenant and agency users
- [ ] **T-048** `mfe-access`: associates, groups, roles, custom roles and permission rules

## Phase 4 — Employees (`services/member-flask`)

- [ ] **T-049** Stack ADR, including encryption of personal data and company-scoped isolation
- [ ] **T-050** Employees: one shared list per company; CRUD, employment status, eligibility facts and dates
- [ ] **T-051** Dependents
- [ ] **T-052** Field-level masking of sensitive fields, with an audited unmask
- [ ] **T-053** Census file import, with validation and an error report
- [ ] **T-054** Invite employees to the member portal (with `identity-go`)
- [ ] **T-055** Publish events: `employee.created`, `employee.eligibility_changed`, `employee.terminated`
- [ ] **T-056** `mfe-members`

## Phase 5 — Products (`services/reference-data-flask`, `services/catalog-flask`, `services/calc-engine-cpp`)

- [ ] **T-057** `reference-data-flask` stack ADR
- [ ] **T-058** Reference data: countries, states and industry codes
- [ ] **T-059** `catalog-flask` stack ADR, including the schema discussion for products, rates, locks and rules
- [ ] **T-060** Product classes, product types and attribute definitions per class
- [ ] **T-061** Coverage tiers, rate components (with default lock policies) and rating factors
- [ ] **T-062** Products: details, attribute values, media, tiers, pricing method, add-ons
- [ ] **T-063** Product rules: configuring the built-in rules, plus expression rules (overrides and extra conditions), validated when saved; visual builder data model
- [ ] **T-064** Vendor products: overrides and effective-dated rate versions (one rate table per version, split into components); versions in use become read-only
- [ ] **T-065** Lock policies: per field and per component; vendor products can adjust them, templates can only tighten them; effective-value calculation. Decide exactly which fields are overridable.
- [ ] **T-066** Vendor users editing their own vendor products
- [ ] **T-067** `calc-engine-cpp` stack ADR
- [ ] **T-068** `calc-engine-cpp`: rate calculation for every pricing method and rating factor
- [ ] **T-069** `calc-engine-cpp`: rule evaluation over gRPC (built-in rules, expression overrides and extra conditions)
- [ ] **T-070** `mfe-catalog`: catalog setup, products, vendor products, and the rule builder (visual + raw)

## Phase 6 — Templates (`services/catalog-flask`)

- [ ] **T-071** Templates and template items, with tenant overrides that only tighten locks
- [ ] **T-072** Validate templates against product rules, and re-check them when new rates are published
- [ ] **T-073** Assign templates to agencies, inherited by sub-agencies, and publish `template.assigned`
- [ ] **T-074** Template screens in `mfe-catalog`

## Phase 7 — Proposals

- [ ] **T-075** `proposal-flask` stack ADR
- [ ] **T-076** Create proposals from a subset of an assigned template's products (the agency's own or a parent's), with a snapshot and versioning
- [ ] **T-077** Agency overrides within locks: rate components, add-ons, display names and other fields
- [ ] **T-078** Contribution rules and a premium quote (`calc-engine-cpp`)
- [ ] **T-079** Prospect proposals: collect onboarding data, sign through a secure link, approval flow when the tax ID already exists
- [ ] **T-080** Send → view → accept a selection (product rules checked) with signature / reject / request a revision
- [ ] **T-081** Expiry, withdrawal, and withdrawal after signing (`proposal.withdraw_signed` permission and its conditions)
- [ ] **T-082** Visibility: an agency sees its own and its sub-agencies' proposals; the company sees all of them
- [ ] **T-083** `document-rust` stack ADR
- [ ] **T-084** `document-rust`: storage and proposal PDFs
- [ ] **T-085** `notification-go` stack ADR, plus emails for proposal and approval events
- [ ] **T-086** `mfe-proposals`: proposal builder, company review and acceptance

## Phase 8 — Plans and enrollment (`services/enrollment-flask`)

- [ ] **T-087** Stack ADR
- [ ] **T-088** Create a plan from `proposal.accepted`: a copy of the accepted items, and the agency of record
- [ ] **T-089** Cancel the plan on `proposal.withdrawn_after_signing`, ending enrollments on the termination date chosen at withdrawal
- [ ] **T-090** Eligibility rules, contribution rules and pay frequencies
- [ ] **T-091** Enrollment windows: initial and open
- [ ] **T-092** Life events and special enrollment windows for one employee
- [ ] **T-093** Employee self-enrollment: elections, tiers, coverage amounts, dependents, add-ons and waivers, with rating factors resolved
- [ ] **T-094** Per-paycheck employee and employer cost (`calc-engine-cpp`)
- [ ] **T-095** Company admin enrolling on behalf of an employee
- [ ] **T-096** `calc-engine-cpp`: auto-enrollment optimizer (budget, priority, product rules)
- [ ] **T-097** Auto-enrollment workflow: runs when setup is complete and for each new or newly eligible employee; never overrides an employee's own choices
- [ ] **T-098** Changing elections (superseding enrollments) during windows and after life events
- [ ] **T-099** Overlapping plans in the same class: enforce product rules across a company's plans
- [ ] **T-100** Terminations, and what happens to enrollments when an employee is terminated
- [ ] **T-101** Plan renewal: renew the plan, or link a new proposal
- [ ] **T-102** `shell-member` and `mfe-self-enrollment`
- [ ] **T-103** `mfe-enrollments`, for company and agency users

## Phase 9 — Billing and money

*To be designed once Phases 1–8 are finished:* commissions (`commission-csharp`), invoicing (`billing-csharp`), and ACH and payments (`payment-csharp`). Each will start with a domain model update and a stack ADR.

## Phase 10 — Integrations and operations

Each item starts with a stack ADR.

- [ ] **T-104** `audit-rust`: hash-chained audit log, covering rule changes, unmasked views and cross-tenant access
- [ ] **T-105** `file-exchange-rust`: SFTP feeds with vendors
- [ ] **T-106** `data-import-rust`: mapping-driven data import for products, organizations and census
- [ ] **T-107** `reporting-flask`: enrollment and census reports (regulatory reports come later, with billing)
- [ ] **T-108** Observability: OpenTelemetry, logs and metrics
- [ ] **T-109** CI that builds only what changed, plus Helm charts
