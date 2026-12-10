# Core Domain Model

**Status:** Draft v2. Under review in T-001. The first round of open questions has been answered.

This document defines the core business entities, how they relate to each other, who can see what, and how a product moves from the catalog to an employee's enrollment.

**Billing, commissions and payments are out of scope here.** They'll be designed once this model is finalized.

---

## 1. Levels of the platform

```
Platform (system)
├── Registries: Agencies, Vendors, Companies, Products, Vendor Products
└── Tenant                     the main business entity; it has an owner
    ├── assigned Agencies      bring companies to the tenant (sub-agencies under them)
    ├── assigned Vendors       provide insurance products
    ├── linked Companies       corporate clients, worked with by one or more agencies
    │   └── Employees          enroll in plans
    └── Templates              bundles of vendor products, assigned to agencies
```

| Level | Who works here | What they do |
|---|---|---|
| **Platform** | System administrators | Create and brand tenants. Maintain the agency, vendor, company and product registries. Turn products into vendor products. Assign agencies and vendors to tenants. Can see everything. |
| **Tenant** | Tenant owner and tenant associates | Manage their assigned agencies and vendors, build templates (with their own overrides), assign templates to agencies, and oversee proposals, plans and enrollments in the tenant. |
| **Agency** | Agency associates | Bring in companies, create proposals from assigned templates (with their own overrides), and send them. A parent agency also sees and manages its sub-agencies' work. |
| **Company** | Company associates (HR / admins) | Review proposals, accept a selection of products, manage employees, run enrollment. They are the only ones, apart from the platform, who see their activity across tenants. |
| **Employee** | The employee | Views the plans offered to them, enrolls themselves and their dependents, and changes their own elections. |
| **Vendor** | Vendor associates | View and maintain their vendor products. Later, also receive enrollment data. |

---

## 2. Glossary

| Term | Meaning |
|---|---|
| **Platform** | The system level, above all tenants. |
| **Tenant** | The main business entity. It has an owner, its own domain, branding and data, and is isolated from other tenants. |
| **Agency** | An organization that brings companies to the platform. It is registered at platform level, can have a parent agency, and is assigned to one or more tenants. |
| **Sub-agency** | An agency whose `parent_agency_id` is set. Its parent sees its companies and proposals, and its templates come from the parent. |
| **Vendor** | An organization that provides insurance products. It is registered at platform level and assigned to tenants. |
| **Company** | A legal employer, registered once at platform level and identified by its tax ID. |
| **Tenant Company** | A company's relationship with one tenant. A company can have relationships with several tenants. |
| **Company–Agency relationship** | Within a tenant, an agency that works with a company. A company can work with several agencies. |
| **Agency of record** | The agency whose proposal a plan came from. It stays fixed for the life of that plan. |
| **Prospect** | A company that isn't onboarded yet. Its details are collected by the proposal sent to it. |
| **Associate** | A person who works for a tenant, agency, company or vendor. An associate is a user with a membership in that organization. |
| **Employee** | A person employed by a company. Has an HR record, and optionally a user account for the employee portal. |
| **Dependent** | A spouse, child or other person an employee can cover under a plan. |
| **Product Class** | A top-level category of insurance product. Classes are ordered for display. |
| **Product Type** | A sub-category within a class. |
| **Specification** | A named attribute defined per class, with a value type (text, yes/no, number, money or percentage). A product holds values for its class's specifications. |
| **Product** | A platform-level insurance product: its details, specification values, media, eligibility, add-ons and rules. |
| **Product Group** | A set of product variants shown to the user as one choice, for example one coverage amount offered as separate age- and state-specific variants. The variant that actually applies is chosen by eligibility such as age, state and tobacco use. |
| **Add-on** | A product that can only be attached to a specific parent product. |
| **Coverage Tier** | Who a product covers: the employee only, employee + spouse, employee + children, or family. |
| **Rate Bucket** | One component of a rate, for example a platform-controlled portion and an agency-adjustable portion. A tier's rate is the sum of its buckets. Each bucket controls whether it can be edited and where it's displayed. |
| **Vendor Product** | A product combined with a vendor. It holds the vendor's rates per tier (broken into buckets) and the platform's overrides to the product's defaults. |
| **Override layer** | A level allowed to modify a product: vendor product (platform) → template (tenant) → proposal (agency). |
| **Product Rule** | A product's own constraint on eligibility, selection or dependencies (§4.4). |
| **Template** | A tenant-owned bundle of vendor products, with the tenant's overrides. |
| **Template Assignment** | Makes a template available to an agency, and so to its sub-agencies, for a date range. |
| **Proposal** | An offer an agency makes to a company (or a prospect), built from an assigned template, with the agency's overrides. |
| **Plan** | What a company gets when it accepts a proposal: a frozen copy of the products, rates and rules it selected. |
| **Enrollment** | An employee's elections in a plan: which products, coverage tiers and dependents. |
| **Auto-enrollment** | The company enrolls eligible employees automatically, following rules such as a budget. |
| **User** | A global login identity. One person has one user account. |
| **Membership** | Links a user to a scope (platform, tenant, agency, company, vendor or employee) with roles. |
| **Role** | A named set of permissions for a scope. Some roles are predefined; tenants can also define custom ones. |
| **Grant** | An explicit permission that gives access across tenants. |
| **Home context** | The organization the user belongs to. It decides branding. |
| **Acting context** | The tenant and organization whose data the user is working with. It decides authorization and data isolation. |

---

## 3. Organizations and people

### 3.1 Organizations

Agencies, vendors and companies are all **registered once at platform level** and **linked to tenants**. The link rows hold the tenant-specific state.

| Entity | Key fields | Owner |
|---|---|---|
| **Tenant** | `id`, `name`, `code`, `status` (`provisioning`, `active`, `suspended`, `closed`), `owner_user_id`, `subdomain`, `custom_domain`, `settings` | `tenant-go` |
| **Agency** | `id`, `name`, `code`, `dba`, `tax_id`, `status`, `parent_agency_id` (optional), `licensed_states[]`, contact | `organization-flask` |
| **TenantAgency** | `tenant_id`, `agency_id`, `status`, `assigned_at`, `assigned_by` | `organization-flask` |
| **Vendor** | `id`, `name`, `code`, `type` (`carrier`, `service_provider`), `status`, contact | `organization-flask` |
| **TenantVendor** | `tenant_id`, `vendor_id`, `status`, `assigned_at` | `organization-flask` |
| **Company** | `id`, `legal_name`, `dba`, `tax_id` (unique), `industry_code`, `formation_state`, `status`, contact, `employee_count` | `organization-flask` |
| **TenantCompany** | `tenant_id`, `company_id`, `status` (`active`, `inactive`), `onboarded_via_proposal_id`, `created_at` | `organization-flask` |
| **CompanyAgency** | `tenant_id`, `company_id`, `agency_id`, `status`, `since` | `organization-flask` |
| **Branding** | `owner_type` (`platform`, `tenant`, `agency`, `company`, `vendor`), `owner_id`, `logo_url`, `favicon_url`, `colors`, `display_name` | Stored by whichever service owns the entity; resolved by `identity-go` (§7) |

**Rules:**

- **An agency's hierarchy can be any depth, but must never form a cycle.** A parent agency sees everything its sub-agencies own, at every level below it. Sub-agencies can't see their parent's data.
- **Templates assigned to a parent agency can also be used by its sub-agencies.**
- **A company can work with several agencies in a tenant** (several `CompanyAgency` rows), and with several tenants (several `TenantCompany` rows).
- **An agency never sees what other agencies offer the company:** not their proposals, plans or enrollments.
- **Only the company itself and the platform can see a company's activity across tenants.** A tenant or agency can't tell whether the company exists in another tenant.

### 3.2 People and access

| Entity | Key fields | Owner |
|---|---|---|
| **User** | `id`, `email` (unique), `first_name`, `last_name`, `status`, `mfa_enabled` | `identity-go` |
| **Membership** | `id`, `user_id`, `scope_type` (`platform`, `tenant`, `agency`, `company`, `vendor`, `employee`), `scope_id`, `roles[]`, `status`, `is_home` | `identity-go` |
| **Permission** | A fixed list defined in code, for example `proposal:create` or `template:assign` | `authz-go` |
| **Role** | `id`, `scope_type`, `tenant_id` (empty for predefined roles), `name`, `permissions[]`, `is_system` | `authz-go` |
| **Grant** | `id`, `grantee` (a tenant, organization or user), `resource_type`, `resource_id` (optional), `actions[]`, `source_tenant_id`, `granted_by`, `expires_at` | `authz-go` |
| **Employee** | `id`, `company_id`, `user_id` (optional), name, `dob`, `ssn` (encrypted), `gender`, `tobacco`, `state`, `hire_date`, `employment_status`, `pay_frequency`, `salary`, `eligibility_date`, `termination_date` | `member-flask` |
| **Dependent** | `id`, `employee_id`, `relationship`, name, `dob`, `ssn` (encrypted), `tobacco` | `member-flask` |

**Employees belong to the company, not to a tenant.** Each tenant linked to the company sees the same employee list. Plans and enrollments are still tenant-scoped (§8 Q3).

---

## 4. Products

> **Provisional.** This section describes the concepts only. The entities and fields below are placeholders. The real product and database structure will be designed from the answers to §8 round 3, and later in the catalog stack ADR (T-054).

### 4.1 Catalog structure

Everything in this table is platform-level and owned by `catalog-flask`.

| Entity | Key fields |
|---|---|
| **ProductClass** | `id`, `name`, `order`, `status` |
| **ProductType** | `id`, `class_id`, `name`, `short_name`, `status` |
| **SpecificationDefinition** | `id`, `class_id`, `name`, `value_type` (`text`, `boolean`, `number`, `money`, `percent`), `order`, `status` |
| **CoverageTier** | `id`, `code` (`employee`, `employee_spouse`, `employee_children`, `family`), `name`, `order` |
| **RateBucket** | `id`, `name`, `description`, `display` (shown in proposal builder / builder preview / proposal preview), `status` |
| **ProductGroup** | `id`, `name`, `short_name`, `selection` (`single_variant`), `status` |
| **Product** | `id`, `class_id`, `type_id`, `group_id` (optional), `name`, `description` (rich text), `image_url`, `specifications[]` (definition + value), `links[]` (video, PDF, page), `eligibility` (§4.4), `allowed_tiers[]`, `include_premium_in_calc`, `status` |
| **ProductAddon** | `parent_product_id`, `addon_product_id`, `default_included`, `status` |
| **ProductRule** | `id`, `product_id`, `type`, `params{}`, `message` (§4.4) |
| **VendorProduct** | `id`, `product_id`, `vendor_id`, `overrides{}`, `rates[]`, `effective_from`, `effective_to`, `status` |
| **Rate** | One row per coverage tier, optionally per age band or state, with `buckets[]` (bucket + amount). `total` is the sum of the buckets. |

### 4.2 Override layers

A product passes through four layers. Each one may change only what the layer above it allows.

```
Product (platform defaults)
  └─▶ VendorProduct   platform overrides, and sets the vendor's rates
        └─▶ TemplateItem    tenant overrides
              └─▶ ProposalItem    agency overrides: editable rate buckets, add-on selection
                    └─▶ PlanProduct    frozen copy at acceptance; no more overrides
```

- **An override policy** controls this. For each overridable field (a specification, a rate bucket, add-ons, eligibility and so on) it records which layers can change it, and within what limits: `locked`, `editable`, or `editable within [min, max]` / `±%`.
- **The platform sets the policy on the vendor product.** A tenant can tighten it for its own template, but never loosen it.
- **Some rate buckets are always locked** below the platform, for example a platform-controlled portion.
- **The effective value at any layer** is the base value with each allowed layer's overrides applied in order. Each layer stores only its own changes.
- **Which fields are overridable, and the exact limits, will be settled while building catalog (T-052) and templates (T-055).**

### 4.3 What each layer can change

| Layer | Can change | Cannot change |
|---|---|---|
| Platform (vendor product) | Anything: details, specifications, eligibility, tiers, every rate bucket, add-ons, rules | — |
| Tenant (template) | Fields and buckets the policy marks editable for tenants; which vendor products are in the template | Locked fields and buckets; the product's identity |
| Agency (proposal) | Rate buckets the policy marks editable for agencies, within limits; which add-ons ship with each product | Which products are in the proposal (fixed by the template); details, specifications, locked buckets |
| Company (acceptance) | Which of the proposal's products it accepts, subject to product rules | Rates, add-ons, details |

### 4.4 Product rules

Each product carries its own rules. They're checked whenever a selection is made: when a tenant adds products to a template, when a company accepts a proposal, and when an employee or auto-enrollment makes elections.

| Rule type | Example | Checked at |
|---|---|---|
| `eligibility.age` | Employee or dependent must be 18–64 | enrollment |
| `eligibility.state` | Available only in specific states | proposal, enrollment |
| `eligibility.tobacco` | Separate tobacco and non-tobacco variants | enrollment |
| `eligibility.industry` | Allowed or excluded industry codes | proposal, acceptance |
| `group.single_variant` | Exactly one variant of a product group applies, chosen by eligibility | enrollment |
| `addon.requires_parent` | An add-on can only be selected with its parent | proposal, acceptance, enrollment |
| `selection.requires` | Product X requires product Y | acceptance, enrollment |
| `selection.excludes` | Product X can't be combined with product Y | acceptance, enrollment |
| `selection.one_of_class` | At most one or exactly one product per class | acceptance, enrollment |
| `selection.min_participation` | At least N% of eligible employees must enroll | plan activation |

New rule types get added as products need them. `catalog-flask` stores the rules and `calc-engine-cpp` evaluates them, so every service applies them the same way.

---

## 5. Templates, proposals, plans and enrollment

### 5.1 Entities

| Entity | Key fields | Owner |
|---|---|---|
| **Template** | `id`, `tenant_id`, `name`, `status`, `effective_from`, `effective_to`, `documents[]` | `catalog-flask` |
| **TemplateItem** | `template_id`, `vendor_product_id`, `overrides{}`, `policy_tightening{}`, `order` | `catalog-flask` |
| **TemplateAssignment** | `template_id`, `tenant_id`, `agency_id`, `effective_from`, `effective_to`. Also usable by the agency's sub-agencies. | `catalog-flask` |
| **Proposal** | `id`, `tenant_id`, `agency_id`, `company_id` (empty for a prospect), `prospect{}` (onboarding data), `template_id`, `template_snapshot`, `contribution_rules`, `plan_effective_date`, `expires_at`, `status`, `version`, `documents[]`, `renewal_of_plan_id` (optional) | `proposal-flask` |
| **ProposalItem** | `proposal_id`, `template_item_ref`, `overrides{}` (rate buckets), `addon_ids[]`, `quoted_rates[]` | `proposal-flask` |
| **Acceptance** | `proposal_id`, `accepted_item_ids[]`, `signed_by` (name, title, email, user), `signed_at`, `signature` | `proposal-flask` |
| **Plan** | `id`, `tenant_id`, `company_id`, `agency_of_record_id`, `proposal_id`, `plan_year_start`, `plan_year_end`, `products_snapshot[]`, `contribution_rules`, `eligibility_rules`, `pay_frequencies[]`, `status`, `previous_plan_id` (for renewals) | `enrollment-flask` |
| **EnrollmentWindow** | `plan_id`, `type` (`initial`, `open`, `special`), `opens_at`, `closes_at` | `enrollment-flask` |
| **AutoEnrollmentPolicy** | `plan_id`, `enabled`, `budget_per_employee`, `max_budget_pct`, `include_dependents`, `product_priority[]` | `enrollment-flask` |
| **Enrollment** | `id`, `tenant_id`, `plan_id`, `employee_id`, `status` (`pending`, `enrolled`, `waived`, `terminated`), `source` (`employee`, `company_admin`, `auto`), `elections[]`, `effective_date`, `termination_date`, `termination_reason`, `superseded_by` | `enrollment-flask` |
| **Election** | `plan_product_id`, `resolved_variant_id` (for product groups), `coverage_tier`, `covered_dependent_ids[]`, `addon_ids[]`, `employee_cost_per_period`, `employer_cost_per_period` | `enrollment-flask` |

### 5.2 Entity relationship diagram

```mermaid
erDiagram
    TENANT ||--o{ TENANT_AGENCY : has
    AGENCY ||--o{ TENANT_AGENCY : "assigned via"
    AGENCY |o--o{ AGENCY : "parent of"
    TENANT ||--o{ TENANT_VENDOR : has
    VENDOR ||--o{ TENANT_VENDOR : "assigned via"
    TENANT ||--o{ TENANT_COMPANY : has
    COMPANY ||--o{ TENANT_COMPANY : "linked via"
    COMPANY ||--o{ COMPANY_AGENCY : "works with"
    AGENCY ||--o{ COMPANY_AGENCY : "works with"
    COMPANY ||--o{ EMPLOYEE : employs
    EMPLOYEE ||--o{ DEPENDENT : has

    USER ||--o{ MEMBERSHIP : has
    MEMBERSHIP }o--o{ ROLE : "holds"
    EMPLOYEE |o--o| USER : "may log in as"

    PRODUCT_CLASS ||--o{ PRODUCT_TYPE : contains
    PRODUCT_CLASS ||--o{ SPECIFICATION_DEFINITION : defines
    PRODUCT_CLASS ||--o{ PRODUCT : categorises
    PRODUCT_GROUP |o--o{ PRODUCT : "variants of"
    PRODUCT ||--o{ PRODUCT_ADDON : "parent of"
    PRODUCT ||--o{ PRODUCT_RULE : has
    PRODUCT ||--o{ VENDOR_PRODUCT : "specialised as"
    VENDOR ||--o{ VENDOR_PRODUCT : provides
    VENDOR_PRODUCT ||--o{ RATE : "priced by"

    TENANT ||--o{ TEMPLATE : owns
    TEMPLATE ||--o{ TEMPLATE_ITEM : contains
    VENDOR_PRODUCT ||--o{ TEMPLATE_ITEM : "used in"
    TEMPLATE ||--o{ TEMPLATE_ASSIGNMENT : "assigned via"
    AGENCY ||--o{ TEMPLATE_ASSIGNMENT : receives

    AGENCY ||--o{ PROPOSAL : creates
    COMPANY |o--o{ PROPOSAL : receives
    TEMPLATE ||--o{ PROPOSAL : "based on"
    PROPOSAL ||--o{ PROPOSAL_ITEM : contains
    PROPOSAL ||--o| ACCEPTANCE : "signed via"
    PROPOSAL |o--o| PLAN : "accepted into"
    PLAN |o--o| PLAN : "renews"
    COMPANY ||--o{ PLAN : has
    PLAN ||--o{ ENROLLMENT_WINDOW : has
    PLAN ||--o| AUTO_ENROLLMENT_POLICY : has
    PLAN ||--o{ ENROLLMENT : "enrolled in"
    EMPLOYEE ||--o{ ENROLLMENT : makes
    ENROLLMENT ||--o{ ELECTION : contains
```

### 5.3 Business flow

```mermaid
flowchart TD
    A[Platform: Product with rules] --> B[Platform: Vendor Product, overrides + bucketed rates]
    B --> C[Platform: assign Vendor to Tenant]
    C --> D[Tenant: Template from Vendor Products, tenant overrides]
    D --> E[Tenant: assign Template to Agency]
    E --> F[Agency or sub-agency: Proposal, agency overrides + add-ons]
    F --> G{Company onboarded?}
    G -- no --> G1[Proposal collects prospect data]
    G -- yes --> H
    G1 --> H[Send Proposal]
    H --> I{Company reviews}
    I -- revision --> F
    I -- reject --> X[Rejected]
    I -- accept a selection, product rules pass --> J[Signed]
    J --> J1[Prospect? create Company + TenantCompany + CompanyAgency]
    J1 --> K[Plan created, agency of record fixed]
    K --> L[Auto-enrollment runs once setup is complete]
    K --> M[Employees self-enroll or change elections]
    N[New employee added] --> L
    L --> O[Enrollments]
    M --> O
    O -.-> P[Billing - later]
    K -. next plan year .-> R[Renew Plan]
    K -. next plan year .-> F
```

### 5.4 Proposals

- **Who creates them:** an agency or sub-agency, from a template assigned to it or to a parent agency, in the acting tenant.
- **Products are fixed by the template.** The agency adjusts only the rate buckets marked editable for agencies (within limits) and chooses which add-ons ship with each product.
- **Prospects:**
  - If the company isn't onboarded yet, the proposal collects its onboarding data (legal details, contacts, census basics).
  - The proposal goes to the prospect's contact. They review it and sign through a secure link, and become the company's first admin.
  - When it's accepted, the company record and its tenant and agency links are created from that data.
- **Acceptance:**
  - The company chooses which of the proposal's products to accept.
  - Product rules (§4.4) must pass.
  - The acceptance is signed, and it creates a plan whose **agency of record** is the proposing agency.
- **Withdrawal after signing:** the only way a plan leaves its agency of record. The plan is cancelled, and the company can then accept another agency's proposal for those products (§8 Q1).
- **Other agencies can still propose.** A company with a plan from one agency can receive and accept proposals and plans from others. Each agency sees only its own.

**Proposal lifecycle:**
- `draft` → `sent` → `viewed` → `accepted` (signed) or `rejected`
- `sent` / `viewed` → `revision_requested` → `draft`. Saving it creates a new version.
- Any unsigned state → `expired` or `withdrawn`
- `accepted` → `withdrawn_after_signing`, which cancels the plan

### 5.5 Plans and renewals

- A plan is a **frozen copy** of the accepted products, with each layer's overrides already applied, plus the rates, add-ons, rules and contribution terms.
- **There are two ways to start the next plan year:**
  - **Renew:** copy the plan into a new plan year with `previous_plan_id` set. Rates can be updated, but only within the override policy.
  - **New proposal:** an agency proposes again, with `renewal_of_plan_id` set.

**Plan lifecycle:**
- `pending` → `active` (on the plan year start date) → `ended`
- `pending` or `active` → `cancelled`

### 5.6 Enrollment and auto-enrollment

- **When auto-enrollment runs:**
  - as soon as the plan is fully set up: active or pending, with an auto-enrollment policy, at least one eligible employee and an open window;
  - again for each **new or newly eligible employee**.
- **Who it enrolls:** only employees who don't already have an election they made themselves. `calc-engine-cpp` chooses products and tiers within the budget, the product priority and the product rules.
- **Employees can change their selection,** including one made by auto-enrollment. A change creates a new enrollment that supersedes the previous one. When changes are allowed is decided in §8 Q5.
- **Product groups:** the variant that applies (age, state, tobacco) is worked out when the election is made, and again when eligibility facts change.

**Enrollment lifecycle:**
- `pending` → `enrolled` or `waived`
- `enrolled` → `terminated`
- `enrolled` → superseded by a newer enrollment

### 5.7 Main events

| Event | Published by | Used by |
|---|---|---|
| `tenant.created` | tenant | identity, organization, catalog, notification |
| `agency.assigned_to_tenant`, `vendor.assigned_to_tenant` | organization | catalog, identity |
| `company.created`, `company.linked_to_tenant`, `company.agency_linked` | organization | member, enrollment, identity |
| `vendor_product.updated` | catalog | (templates are re-validated) |
| `template.assigned` | catalog | proposal, notification |
| `proposal.sent`, `proposal.accepted`, `proposal.rejected`, `proposal.withdrawn_after_signing` | proposal | notification, organization (prospect onboarding), enrollment |
| `plan.created`, `plan.activated`, `plan.cancelled`, `plan.renewed` | enrollment | notification, billing (later) |
| `employee.created`, `employee.eligibility_changed`, `employee.terminated` | member | enrollment (auto-enrollment trigger), identity |
| `enrollment.completed`, `enrollment.changed`, `enrollment.terminated` | enrollment | notification, billing (later), file-exchange (later) |

---

## 6. Roles and visibility

### 6.1 One user, many memberships

A person has **one user account** and one or more memberships. Exactly one membership is marked `is_home`; it decides branding.

| Person | Memberships |
|---|---|
| System admin | `platform` → `system_admin` |
| Tenant owner | `tenant:T1` → `owner` (home) |
| Agency associate | `agency:A1` → `agency_associate` (home). Works in every tenant A1 is assigned to. |
| Parent agency admin | `agency:A0` → `agency_admin` (home). Also sees A0's sub-agencies. |
| Company HR | `company:C1` → `company_admin` (home). Sees C1 in every tenant it's linked to. |
| Employee | `employee:E1` → `employee` (home) |
| Vendor associate | `vendor:V1` → `vendor_associate` (home) |

### 6.2 Roles

- **Predefined roles** are available in every tenant:

  | Scope | Roles |
  |---|---|
  | platform | `system_admin`, `system_support` (read-only) |
  | tenant | `owner`, `admin`, `associate` |
  | agency | `agency_admin`, `agency_associate` |
  | company | `company_admin`, `company_associate` |
  | vendor | `vendor_admin`, `vendor_associate` |
  | employee | `employee` |

- **Custom roles (first version):**
  - tenant owners and admins can create roles for the tenant, agency, company and vendor scopes inside their tenant;
  - a custom role is built from the fixed permission list;
  - it can never include a permission the creator doesn't have.

### 6.3 Who can see what

| Scope | Can see |
|---|---|
| **Platform** | Everything, across all tenants. |
| **Tenant** | Everything inside the tenant: assigned agencies and vendors, linked companies and their employees, templates, and every agency's proposals, plans and enrollments in the tenant. Nothing from other tenants, including whether a company is linked elsewhere. |
| **Agency** | Within the acting tenant, and only if the agency is assigned to it: companies it works with, templates assigned to it or its parents, and **its own** proposals, plans and enrollments, plus those of its sub-agencies at any depth. Never another agency's offers to the same company. Access to employee data is decided in §8 Q2. |
| **Company** | Its own profile, every proposal it received, its plans, employees and enrollments, **across all tenants it's linked to**. It switches the acting tenant to work in each one. |
| **Employee** | Their own profile and dependents, the plans offered to them and their own enrollments, across tenants. |
| **Vendor** | Its own vendor products. Enrollment data for its products comes later. |

### 6.4 Cross-tenant access

- **Through an assignment or link.**
  - An agency or vendor assigned to several tenants can work in each of them.
  - A company linked to several tenants can see all its links.
  - In both cases the user switches the acting tenant explicitly, and each tenant's data stays separate.
- **Through an explicit grant.**
  - A tenant shares a specific resource or resource type with another tenant, organization or user.
  - A grant always names the resource type, the actions allowed and the source tenant.
  - Grants are created only by the source tenant's owner or admin, or by the platform.
  - `authz-go` checks them, and every cross-tenant read is written to the audit log.
- **Tenants and agencies are never told** that a company, employee or proposal exists in another tenant. Duplicate checks, such as matching a tax ID during prospect onboarding, must not reveal this (§8 Q6).

---

## 7. Contexts and branding

| Context | Example value | Used for |
|---|---|---|
| **Home** | `agency:A1` | Branding, the user's default navigation |
| **Acting** | `tenant:T2`, `agency:A1` | Authorization checks and the database tenant filter (`app.tenant_id`) |

**A user's branding never changes when they switch the acting tenant.**

### Branding resolution

Start from the home membership and use the first match:

| Home scope | Resolution order |
|---|---|
| Agency | agency → parent agencies (nearest first) → acting tenant → platform default |
| Company | company → acting tenant → platform default |
| Employee | employer company → acting tenant → platform default |
| Vendor | vendor → platform default |
| Tenant | tenant → platform default |
| Platform | platform default |

`identity-go` exposes `GET /me/context`. It returns the user, their memberships, the current home and acting contexts, and the **resolved branding**. The shell calls it on load.

**Before login,** branding comes from the host: custom domain or subdomain → tenant → platform default.

---

## 8. Open questions

### Round 1 — answered

| # | Question | Decision |
|---|---|---|
| 1 | Agency hierarchy | Parents see their sub-agencies' companies and proposals. Sub-agencies can use their parents' templates. |
| 2 | Company and agency | A company can work with several agencies. A signed proposal ties that plan to its agency of record unless it is withdrawn after signing. Agencies never see each other's offers. |
| 3 | A company in several tenants | Allowed. Only the company and the platform see the cross-tenant picture. |
| 4 | Who maintains vendor products | The platform owns products and vendor products. Overrides are layered: vendor product (platform) → template (tenant) → proposal (agency). Some rate portions are locked. Details are settled while building. |
| 5 | Proposal scope | Agencies can't change products, but can change editable rate portions and the add-ons. Companies accept a selection, subject to product rules. |
| 6 | Prospects | The proposal collects onboarding data. Acceptance creates the company. |
| 7 | Renewals | Both: renew the plan, or start a new proposal. |
| 8 | Auto-enrollment | Runs as soon as setup is complete, and for each new employee. Employees can change the selection. |
| 9 | Vendor users | Yes, in the first version. |
| 10 | Custom roles | Yes, in the first version. |

### Round 2 — open

1. **Withdrawal after signing.** Who can do it: the company, the agency, the tenant? Is there a deadline (for example, before the plan year starts)? What happens to enrollments that already exist?
2. **Agency access to employees.** Does an agency see the company's full employee list, or only employees eligible for or enrolled in its own plans? What about sensitive fields like SSN and salary?
3. **One employee list across tenants.** Is the company's employee list shared by every tenant it's linked to (current draft), or does each tenant keep its own copy?
4. **Products in a proposal.** Does a proposal always contain every product in the template, or can the agency leave some out (without changing them)?
5. **When employees can change elections.** At any time, only during an enrollment window, or also after a qualifying life event?
6. **Prospect tax ID matches an existing company.** Should the system link to the existing company silently when it's accepted (after the company confirms), without telling the agency or tenant that the company already exists elsewhere?
7. **Sub-agencies and tenants.** Is a sub-agency automatically assigned to the same tenants as its parent, or assigned separately?
8. **Several plans in the same product class.** Can a company hold active plans with the same class (for example two plans in the same class from different agencies) in the same tenant and period? If yes, which rule stops an employee enrolling in both?

---

## 9. Modeling rules

1. **Every row has an explicit isolation key.**
   - Tenant-scoped rows (templates, proposals, plans, enrollments, link rows) carry `tenant_id`, enforced by Postgres row-level security.
   - Company-owned rows (employees, dependents) carry `company_id`. They're readable by a tenant only while an active `TenantCompany` link exists.
   - Platform registries (agencies, vendors, companies, products) carry neither and are only writable by the platform.
2. **Copy data at each hand-off.**
   - A proposal stores a copy of its template and its effective rates when it's sent.
   - A plan stores a copy of the accepted items.
   - Later catalog or template changes never alter something already sent or accepted.
3. **Store overrides as changes only.** Each layer stores only what it changed, and the effective value is computed. The override policy is checked on every write.
4. **Money uses `Decimal` and `NUMERIC(…)`, never floats.**
   - A rate's total is always the sum of its buckets.
   - Rates store their currency and billing period.
5. **Soft delete only.** Deleting an organization deactivates it and its memberships and revokes its grants. History is kept.
6. **Encrypt sensitive personal data at rest.** SSNs and dates of birth are encrypted at the field level, masked in API responses by default, and never logged.
7. **IDs are UUIDv7.** They sort by creation time.

---

## 10. Request walkthroughs

### 10.1 An agency associate lists their companies

1. The user logs in at `t1.example.com`. Home context `agency:A1`; acting context `tenant:T1, agency:A1`.
2. They call `GET /companies`. The gateway verifies the JWT, checks the membership in `agency:A1`, and checks A1 is assigned to T1.
3. `organization-flask` returns companies with an active `CompanyAgency` row for T1 and agency A1 **or any of A1's sub-agencies**.
4. The results show nothing about other agencies working with these companies, or other tenants. Branding: A1.

### 10.2 A company reviews two agencies' proposals

1. Company C1 works with A1 and A2 in T1. C1's admin sees both agencies' proposals.
2. They accept A1's proposal, selecting only some of its products. Product rules pass, and a plan is created with A1 as agency of record.
3. A2 can still send C1 proposals for other products. A2 never sees A1's proposal or plan.

### 10.3 A prospect is onboarded through a proposal

1. A1 creates a proposal for a prospect, filling in its legal details, tax ID and a contact email.
2. The contact gets a secure link, reviews the proposal, and signs it.
3. Acceptance creates the `Company`, `TenantCompany` and `CompanyAgency` records, invites the contact as `company_admin`, and creates the plan.

### 10.4 A new employee is auto-enrolled, then changes the selection

1. HR adds employee E9. `member-flask` publishes `employee.created`.
2. `enrollment-flask` finds C1's active plan with an auto-enrollment policy and an open window. `calc-engine-cpp` chooses products and tiers within the budget and the product rules. An enrollment is created with `source = auto`.
3. E9 logs in (branding: C1 → T1), changes to a different coverage tier, and a new enrollment supersedes the auto one.
