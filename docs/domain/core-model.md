# Core Domain Model

**Status:** Agreed (v3, 2026-12-10). Changes from now on are recorded as ADRs or new decision rounds in §10.

This document defines the core business entities, how they relate to each other, who can do what, and how a product moves from the catalog to an employee's enrollment.

**This is a conceptual model.** Database structures are designed per service in each stack ADR, and discussed before they're built.

**Billing, commissions and payments are out of scope here.** They'll be designed once this model is finalized.

---

## 1. Levels of the platform

```
Platform (system)
├── Registries: Agencies, Vendors, Companies, Products, Vendor Products
└── Tenant                     the main business entity; it has an owner
    ├── assigned Agencies      bring companies to the tenant (sub-agencies inherit the assignment)
    ├── assigned Vendors       provide insurance products
    ├── linked Companies       corporate clients, worked with by one or more agencies
    │   └── Employees          one shared list per company; enroll in plans
    └── Templates              bundles of vendor products, assigned to agencies
```

| Level | Who works here | What they do |
|---|---|---|
| **Platform** | System administrators | Create and brand tenants. Maintain the registries. Assign agencies and vendors to tenants. Approve sensitive actions (§7). Can see everything. |
| **Tenant** | Tenant owner and tenant associates | Manage their assigned agencies and vendors, build templates (with their own overrides), assign templates to agencies, and oversee proposals, plans and enrollments in the tenant. |
| **Agency** | Agency associates | Bring in companies, create proposals from a subset of an assigned template's products (with their own overrides), and send them. A parent agency also sees and manages its sub-agencies' work. |
| **Company** | Company associates (HR / admins) | Review proposals, accept a selection of products, manage employees, run enrollment. They are the only ones, apart from the platform, who see their activity across tenants. |
| **Employee** | The employee | Views the plans offered to them, enrolls themselves and their dependents, and changes elections during windows or after a life event. |
| **Vendor** | Vendor associates | Maintain their own vendor products directly, within their permissions. Later, also receive enrollment data. |

---

## 2. Glossary

| Term | Meaning |
|---|---|
| **Platform** | The system level, above all tenants. |
| **Tenant** | The main business entity. It has an owner, its own domain, branding and data, and is isolated from other tenants. |
| **Agency** | An organization that brings companies to the platform. It is registered at platform level, can have a parent agency, and is assigned to one or more tenants. |
| **Sub-agency** | An agency with a parent. It inherits the parent's tenant assignments and can use its templates. Its parent sees its work. |
| **Vendor** | An organization that provides insurance products. It is registered at platform level and assigned to tenants. |
| **Company** | A legal employer, registered once at platform level and identified by its tax ID. |
| **Tenant Company** | A company's relationship with one tenant. A company can have relationships with several tenants. |
| **Company–Agency relationship** | Within a tenant, an agency that works with a company. A company can work with several agencies. |
| **Agency of record** | The agency whose proposal a plan came from. It stays fixed for the life of that plan. |
| **Prospect** | A company that isn't onboarded yet. Its details are collected by the proposal sent to it. |
| **Associate** | A person who works for a tenant, agency, company or vendor. An associate is a user with a membership in that organization. |
| **Employee** | A person employed by a company. Has an HR record, and optionally a user account for the employee portal. |
| **Dependent** | A spouse, child or other person an employee can cover under a plan. |
| **Product Class** | The top level of the two-level product categorization. Each class defines the attributes its products have. |
| **Product Type** | The second level, within a class. |
| **Attribute Definition** | An attribute that every product in a class has: name, value type (text, yes/no, number, money, percentage) and display order. |
| **Product** | A platform-level insurance product: details, attribute values, media, allowed coverage tiers, pricing method, rating factors and rules. |
| **Add-on** | A full product that can only be selected together with a specific parent product. |
| **Coverage Tier** | Who a product covers, for example employee only or family. The platform keeps one list; each product picks the tiers it offers. |
| **Pricing Method** | How a product's cost is calculated: flat per tier, age-banded, per unit of coverage, or a percentage of salary. |
| **Rating Factor** | A characteristic the rate depends on, such as age band, state or tobacco use. The list can grow. |
| **Rate Component** | One portion of a rate. The platform keeps one global list of components. A rate's total is the sum of its components. |
| **Lock Policy** | Says who can change a field or rate component, and within what limits. |
| **Vendor Product** | A product combined with a vendor. It holds the vendor's effective-dated rate versions and the platform's or vendor's overrides. |
| **Rate Version** | A complete set of rates for a vendor product, valid for an effective date range. |
| **Override layer** | A level allowed to modify a product: vendor product (platform or vendor) → template (tenant) → proposal (agency). |
| **Built-in Rule** | A product rule type written in code and configured with values per product, such as age eligibility or state availability (§4.6). |
| **Rule Expression** | A product rule or permission condition written in the platform's expression language. It can override a built-in rule or add an extra condition (§4.6). |
| **Template** | A tenant-owned bundle of vendor products, with the tenant's overrides. |
| **Template Assignment** | Makes a template available to an agency, and so to its sub-agencies, for a date range. |
| **Proposal** | An offer an agency makes to a company (or a prospect), built from a subset of an assigned template's products, with the agency's overrides. |
| **Plan** | What a company gets when it accepts a proposal: a frozen copy of the products, rates and rules it selected. |
| **Enrollment** | An employee's elections in a plan: which products, coverage tiers, coverage amounts and dependents. |
| **Qualifying Life Event** | An event such as marriage or a birth that opens a special enrollment window for one employee. |
| **Auto-enrollment** | The company enrolls eligible employees automatically, following rules such as a budget. |
| **Approval** | A request a platform admin must approve before a sensitive action takes effect (§7). |
| **User** | A global login identity. One person has one user account. |
| **Membership** | Links a user to a scope (platform, tenant, agency, company, vendor or employee). |
| **Group** | A named set of users within a scope, used for granting permissions together. |
| **Role** | A named set of permission rules. Some roles are predefined; tenants can also define custom ones. |
| **Permission Rule** | Who (user, group or role) can or cannot do which action, on which resource, in what scope, under what condition (§6). |
| **Home context** | The organization the user belongs to. It decides branding. |
| **Acting context** | The tenant and organization whose data the user is working with. It decides authorization and data isolation. |

---

## 3. Organizations and people

### 3.1 Organizations

Agencies, vendors and companies are all **registered once at platform level** and **linked to tenants**. The link records hold the tenant-specific state.

| Entity | Key information | Owner |
|---|---|---|
| **Tenant** | name, code, status (provisioning, active, suspended, closed), owner, subdomain, custom domain, settings | `tenant-go` |
| **Agency** | name, code, doing-business-as name, tax ID, status, parent agency, licensed states, contact | `organization-flask` |
| **Tenant ↔ Agency** | status, when and by whom it was assigned. Sub-agencies inherit it automatically. | `organization-flask` |
| **Vendor** | name, code, kind (carrier or service provider), status, contact | `organization-flask` |
| **Tenant ↔ Vendor** | status, when it was assigned | `organization-flask` |
| **Company** | legal name, doing-business-as name, tax ID (unique), industry code, formation state, status, contact, employee count | `organization-flask` |
| **Tenant ↔ Company** | status, the proposal it was onboarded through, created date | `organization-flask` |
| **Company ↔ Agency** (within a tenant) | status, since | `organization-flask` |
| **Branding** | owner (platform, tenant, agency, company or vendor), logo, favicon, colors, display name | Stored by whichever service owns the entity; resolved by `identity-go` (§8) |

**Rules:**

- **An agency's hierarchy can be any depth, but must never form a cycle.**
- **A sub-agency inherits all its parent's tenant assignments.** Removing the parent from a tenant removes its sub-agencies from that tenant too.
- **A parent agency sees everything its sub-agencies own**, at every level below it. Sub-agencies can't see their parent's data.
- **Sub-agencies can use templates assigned to their parent.**
- **A company can work with several agencies in a tenant, and with several tenants.**
- **Agencies never see what other agencies offer the same company.**
- **Only the company itself and the platform can see a company's activity across tenants.**

### 3.2 People

| Entity | Key information | Owner |
|---|---|---|
| **User** | email (unique), name, status, MFA settings | `identity-go` |
| **Membership** | user, scope type and scope, status, whether it's the home membership | `identity-go` |
| **Group** | scope, name, members | `authz-go` |
| **Employee** | company, linked user (optional), name, date of birth, SSN, gender, tobacco use, state, hire date, employment status, pay frequency, salary, eligibility date, termination date | `member-flask` |
| **Dependent** | employee, relationship, name, date of birth, SSN, tobacco use | `member-flask` |

**Rules:**

- **One shared employee list per company.** Every tenant linked to the company works from the same list. Plans and enrollments stay separate per tenant.
- **Which employees an agency or tenant can see is decided by permissions.** By default, an agency's roles only see employees who are eligible for or enrolled in its own plans. The company can widen that.
- **Sensitive fields** (SSN, date of birth, salary) are **masked by default**. Seeing a full value needs a separate field-level permission, and every unmasked view is written to the audit log.

---

## 4. Products

### 4.1 Catalog structure

All of this is platform-level and owned by `catalog-flask`.

- **Categories have exactly two levels: class → type.**
- **Attributes are defined per class.** Every product in the class fills in values for the class's attribute definitions, so products can be compared like for like.
- **One product covers all its variations.** Differences by age, state, tobacco use and so on are handled through eligibility rules and rate tables. There are no separate variant products.
- **Coverage tiers** come from one platform list. Each product picks the tiers it offers.
- **Add-ons are full products** with their own class, attributes, rates and rules. They can only be selected together with their parent product.
- **Media** (documents, videos, links) can be attached to products.

### 4.2 Pricing

A product has one **pricing method**:

| Method | How the cost is calculated |
|---|---|
| **Flat per tier** | A fixed amount for each coverage tier. |
| **Age-banded** | An amount for each age band, by tier or per person. |
| **Per unit of coverage** | An amount per unit of benefit (for example per $1,000). The total scales with the coverage amount chosen. |
| **Percentage of salary** | A percentage of the employee's salary, optionally with a floor and a cap. |

- **Rating factors** further divide any method. Examples: state, tobacco use, age band. The list of factors can grow over time without changing the model.
- **A rate table** has one entry per combination of tier and rating factors that the product uses.
- **Each entry is split into rate components** taken from the platform's global list. The entry's total is the sum of its components.
- **Money is always an exact decimal,** never a float.

### 4.3 Vendor products and rate versions

- A **vendor product** combines a product with a vendor.
- It holds **rate versions**. Each version is a complete rate table with an effective date range.
- New rates are added as a new version. Old versions are kept.
- **A rate version that's in use is read-only.** Once a sent proposal or an active plan uses it, any change has to be saved as a new version with a new effective date.
- Proposals and plans use the version that's valid for their effective dates.
- **Vendor users maintain their own vendor products directly**, within their permissions. System admins can maintain every vendor product.

### 4.4 Override layers and lock policies

```
Product (platform defaults)
  └─▶ Vendor Product   platform or vendor: overrides, and the rate versions
        └─▶ Template Item    tenant overrides
              └─▶ Proposal Item    agency overrides: editable rates, add-ons, display name, …
                    └─▶ Plan Product    frozen copy at acceptance; no more overrides
```

- **Every overridable thing has a lock policy:** each rate component, display name, description, add-on selection, attribute value and so on. The policy says which layers can change it, and within what limits: `locked`, `editable`, `editable within [min, max]`, or `editable within ±%`.
- **Rate components** carry a **default lock policy** set by the platform. A vendor product can adjust it. A template can only **tighten** it, never loosen it.
- **Each layer stores only its own changes.** The effective value is the base value with each allowed layer's changes applied in order.
- **Exactly which fields are overridable, and their default limits,** will be decided while building the catalog (T-061) and templates (T-063).

### 4.5 What each layer can change

| Layer | Can change | Cannot change |
|---|---|---|
| Platform or vendor (vendor product) | Anything the vendor product's permissions allow: details, attributes, eligibility, tiers, rate versions, component locks, add-ons, rules | — |
| Tenant (template) | Which vendor products are in the template; fields and components the policy marks editable for tenants; it can tighten locks | Locked fields and components; the product's identity |
| Agency (proposal) | **Which of the template's products to include (a subset)**; editable rate components within limits; which add-ons ship with each product; display name and other fields the policy allows | Adding products the template doesn't have; locked fields and components |
| Company (acceptance) | Which of the proposal's products it accepts, subject to product rules | Rates, add-ons, details |

### 4.6 Product rules (built-in rules + expressions)

Product rules come in two kinds:

**1. Built-in rules**, written in code and configured with values per product. They cover the common cases:

| Built-in rule | Configured with |
|---|---|
| Age eligibility and age bands | minimum and maximum age; the band boundaries used for rating |
| State availability | allowed or excluded states |
| Tobacco use | whether tobacco and non-tobacco rates apply |
| Industry eligibility | allowed or excluded industry codes |
| Requires / excludes | the other product(s) |
| One per class | at most one, or exactly one |
| Add-on requires parent | (automatic for add-ons) |
| Minimum participation | the percentage of eligible employees |

**2. Expression rules**, written in one platform-wide expression language for anything the built-in rules don't cover. Examples:

```
employee.age >= 18 && employee.age <= 64
employee.state in product.allowed_states
selection.contains(product("X")) || !selection.contains(product("Y"))
plan.participation_rate >= 0.25
```

**How the two combine:**

- **An expression can override a built-in rule.** It replaces that rule's result for the product, for example a custom age condition instead of the standard age eligibility.
- **Expressions can also add extra conditions** that apply alongside the built-in rules.
- **Built-in rules are checked first.** For each one, if an expression overrides it, the expression's result is used instead. Then the extra expressions are checked.

**When rules are checked:**

- when a product is added to a template;
- when an agency builds a proposal;
- when a company accepts (its selection);
- when an employee or auto-enrollment makes elections;
- at plan activation.

**Other points:**

- **Every rule is evaluated in one place** (`calc-engine-cpp`), so every service gets the same answer.
- **Rules are validated when they're saved** for syntax, allowed variables and type correctness. Each rule has a message to show when it fails.
- **Admins build expressions in a visual builder** (fields, operators, values). Advanced users can switch to editing the raw expression.
- **The same expression language is used for permission conditions** (§6).
- **The language is chosen in an ADR** (T-002 / T-054). Common Expression Language (CEL) is the leading candidate: it is non-Turing-complete, safe to run, and has implementations in Go, C++, Python and Rust.

---

## 5. Templates, proposals, plans and enrollment

### 5.1 Entities

| Entity | Key information | Owner |
|---|---|---|
| **Template** | tenant, name, status, effective dates, documents | `catalog-flask` |
| **Template Item** | vendor product, tenant overrides, tightened locks, display order | `catalog-flask` |
| **Template Assignment** | template, agency (and so its sub-agencies), effective dates | `catalog-flask` |
| **Proposal** | tenant, agency, company (or prospect onboarding data), template and a copy of it, contribution rules, plan effective date, expiry, status, version, documents, the plan it renews (optional) | `proposal-flask` |
| **Proposal Item** | the template item it came from, agency overrides (rates, display name, …), selected add-ons, quoted rates | `proposal-flask` |
| **Acceptance** | the accepted items, the signer (name, title, email, user), signed date, signature | `proposal-flask` |
| **Plan** | tenant, company, agency of record, proposal, plan year, copy of the accepted products, contribution rules, eligibility rules, pay frequencies, status, previous plan (for renewals) | `enrollment-flask` |
| **Enrollment Window** | plan, kind (initial, open, or special for a life event), opens, closes, the employee it applies to (special windows only) | `enrollment-flask` |
| **Life Event** | employee, kind, event date, reported date, status, evidence | `enrollment-flask` |
| **Auto-enrollment Policy** | plan, enabled, budget per employee, maximum budget %, include dependents, product priority | `enrollment-flask` |
| **Enrollment** | tenant, plan, employee, status, source (employee, company admin or auto), elections, effective date, termination, which enrollment it supersedes | `enrollment-flask` |
| **Election** | plan product, coverage tier, coverage amount (for per-unit products), covered dependents, add-ons, employee and employer cost per pay period | `enrollment-flask` |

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
    USER }o--o{ GROUP : "member of"
    MEMBERSHIP }o--o{ ROLE : holds
    ROLE ||--o{ PERMISSION_RULE : contains
    GROUP ||--o{ PERMISSION_RULE : has
    USER ||--o{ PERMISSION_RULE : has
    EMPLOYEE |o--o| USER : "may log in as"

    PRODUCT_CLASS ||--o{ PRODUCT_TYPE : contains
    PRODUCT_CLASS ||--o{ ATTRIBUTE_DEFINITION : defines
    PRODUCT_TYPE ||--o{ PRODUCT : categorises
    PRODUCT ||--o{ PRODUCT : "add-on of"
    PRODUCT ||--o{ PRODUCT_RULE : has
    PRODUCT ||--o{ VENDOR_PRODUCT : "specialised as"
    VENDOR ||--o{ VENDOR_PRODUCT : provides
    VENDOR_PRODUCT ||--o{ RATE_VERSION : "priced by"
    RATE_VERSION ||--o{ RATE_ENTRY : contains
    RATE_COMPONENT ||--o{ RATE_ENTRY : "portion of"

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
    PLAN |o--o| PLAN : renews
    COMPANY ||--o{ PLAN : has
    PLAN ||--o{ ENROLLMENT_WINDOW : has
    EMPLOYEE ||--o{ LIFE_EVENT : reports
    LIFE_EVENT |o--o| ENROLLMENT_WINDOW : opens
    PLAN ||--o| AUTO_ENROLLMENT_POLICY : has
    PLAN ||--o{ ENROLLMENT : "enrolled in"
    EMPLOYEE ||--o{ ENROLLMENT : makes
    ENROLLMENT ||--o{ ELECTION : contains

    APPROVAL }o--|| USER : "requested by"
```

### 5.3 Business flow

```mermaid
flowchart TD
    A[Platform: Product with rules] --> B[Platform or Vendor: Vendor Product + rate versions]
    B --> C[Platform: assign Vendor to Tenant]
    C --> D[Tenant: Template from Vendor Products, tenant overrides]
    D --> E[Tenant: assign Template to Agency]
    E --> F[Agency or sub-agency: Proposal from a subset, agency overrides]
    F --> G{Company onboarded?}
    G -- no --> G1[Proposal collects prospect data]
    G -- yes --> H
    G1 --> H[Send Proposal]
    H --> I{Company reviews}
    I -- revision --> F
    I -- reject --> X[Rejected]
    I -- accept a selection, rules pass --> J[Signed]
    J --> J1{Prospect?}
    J1 -- new tax ID --> J2[Create Company + links]
    J1 -- tax ID already exists --> J3[Company confirms, platform admin approves, link]
    J1 -- existing company --> K
    J2 --> K[Plan created, agency of record fixed]
    J3 --> K
    K --> L[Auto-enrollment once setup is complete]
    N[New or newly eligible employee] --> L
    K --> M[Employees self-enroll]
    Q[Life event] --> M
    L --> O[Enrollments]
    M --> O
    O -.-> P[Billing - later]
    K -. next plan year .-> R[Renew Plan]
    K -. next plan year .-> F
```

### 5.4 Proposals

- **Who creates them:** an agency or sub-agency, from a template assigned to it or to a parent agency, in the acting tenant.
- **Products:** the agency picks a **subset of the template's products** and can't add others.
- **Agency overrides:** within the lock policy, the agency can change editable rate components, which add-ons ship with each product, display names and other fields the policy allows.
- **Prospects:**
  - The proposal collects the company's onboarding data.
  - The prospect's contact reviews and signs through a secure link, and becomes the company's first admin.
  - If the tax ID matches an existing company, the company must confirm it's the same company **and a platform admin must approve** the link (§7). The agency and tenant are never told the company already existed.
- **Acceptance:**
  - The company chooses which of the proposal's products to accept.
  - Product rules must pass.
  - The acceptance is signed, and it creates a plan whose **agency of record** is the proposing agency.
- **Withdrawal after signing:**
  - Allowed only for users who hold the `proposal.withdraw_signed` permission. That can be any of the company, the agency or the tenant, depending on their agreement.
  - It can carry conditions, for example "only before the plan year starts".
  - It cancels the plan. Whoever withdraws chooses the termination date, within the permission's conditions, and every enrollment in the plan ends on that date.
- **Other agencies can still propose to the company.** Each agency sees only its own proposals and plans.

**Proposal lifecycle:**
- `draft` → `sent` → `viewed` → `accepted` (signed) or `rejected`
- `sent` / `viewed` → `revision_requested` → `draft`. Saving it creates a new version.
- Any unsigned state → `expired` or `withdrawn`
- `accepted` → `withdrawn_after_signing`, which cancels the plan

### 5.5 Plans and renewals

- A plan is a **frozen copy** of the accepted products, with each layer's overrides already applied, plus the rates, add-ons, rules and contribution terms.
- **A company can have several active plans in the same product class**, for example from different agencies. Whether an employee can hold products from more than one of them is decided by the **products' own rules**.
- **There are two ways to start the next plan year:**
  - **Renew** the plan into a new plan year, with rate changes allowed within the lock policy.
  - Accept a **new proposal** that renews the plan.

**Plan lifecycle:**
- `pending` → `active` → `ended`
- `pending` or `active` → `cancelled`

### 5.6 Enrollment and auto-enrollment

- **Auto-enrollment runs:**
  - as soon as a plan's setup is complete;
  - for every new or newly eligible employee.
- **Who auto-enrollment enrolls:** only employees with no election they made themselves. `calc-engine-cpp` chooses products, tiers and coverage amounts within the budget, the product priority and the product rules.
- **When employees can change elections,** including ones made by auto-enrollment:
  - while an **initial or open enrollment window** is open;
  - after a **qualifying life event**, which opens a **special window** just for that employee.

  Each change creates a new enrollment that supersedes the previous one.
- **Rating factors are worked out when the election is made,** and again when the employee's facts change (age band, state, tobacco use).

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
| `vendor_product.rates_published` | catalog | proposal, notification |
| `template.assigned` | catalog | proposal, notification |
| `proposal.sent`, `proposal.accepted`, `proposal.rejected`, `proposal.withdrawn_after_signing` | proposal | notification, organization, enrollment |
| `approval.requested`, `approval.decided` | the service asking for approval | notification, the requesting service |
| `plan.created`, `plan.activated`, `plan.cancelled`, `plan.renewed` | enrollment | notification, billing (later) |
| `employee.created`, `employee.eligibility_changed`, `employee.terminated` | member | enrollment, identity |
| `life_event.approved` | enrollment | notification |
| `enrollment.completed`, `enrollment.changed`, `enrollment.terminated` | enrollment | notification, billing (later), file-exchange (later) |

---

## 6. Permissions

`authz-go` owns permissions. The aim is a flexible model that tenants can tailor to their agreements, without code changes.

### 6.1 The building blocks

| Concept | Meaning |
|---|---|
| **Resource type** | A business object, such as `company`, `employee`, `proposal`, `template` or `vendor_product`. |
| **Action** | What is done to it. The standard actions are `read`, `create`, `update`, `delete` and `manage`. Business actions are added per resource, for example `proposal.send`, `proposal.withdraw_signed` or `template.assign`. |
| **Subject** | Who a rule applies to: a **user**, a **group** or a **role**. |
| **Effect** | `allow` or `deny`. |
| **Scope** | Which resources the rule covers: `all` in the acting context, `own` (the subject's own organization), `own_and_descendants` (for example a parent agency and its sub-agencies), or `specific` (a list of resource IDs). |
| **Condition** | An optional expression in the platform expression language (§4.6), for example `plan.start_date > now()` or `employee.company_id in subject.company_ids`. |
| **Field rule** | An optional restriction on individual fields: `hidden`, `masked` or `read_only`. For example, SSN is masked unless the subject has `employee.ssn.read`. |
| **Priority** | Breaks ties between rules at the same level. |
| **Tenant modules** | Each tenant switches whole resource areas on or off. A rule for a module that's switched off has no effect. |

### 6.2 How a decision is made

1. Collect the rules that match the subject's user, groups and roles, the resource type and the action, within the acting context.
2. **Deny wins.** An applicable `deny` beats any `allow`.
3. Otherwise **the more specific subject wins:** a user rule beats a group rule, which beats a role rule. Within the same level, the higher priority wins.
4. Evaluate conditions against the request and the resource.
5. Return **allow or deny**, together with:
   - the **scope filter** (the allowed and denied sets), so services can filter lists in the database;
   - the **field rules**, so services can mask or hide fields.

**Implementation rules:**

- **Scope sets are typed ID sets, never string matching.**
- **Every rule change is audited.**
- **Decisions are cached per user and context,** and the cache is invalidated by rule-change events.

### 6.3 Roles and groups

- **Predefined roles** in every tenant:

  | Scope | Roles |
  |---|---|
  | platform | `system_admin`, `system_support` (read-only) |
  | tenant | `owner`, `admin`, `associate` |
  | agency | `agency_admin`, `agency_associate` |
  | company | `company_admin`, `company_associate` |
  | vendor | `vendor_admin`, `vendor_associate` |
  | employee | `employee` |

- **Custom roles** are available in the first version:
  - tenant owners and admins can create them for any scope inside their tenant;
  - a custom role can never grant more than its creator has.
- **Groups** let a set of users share rules. For example, "proposal reviewers" at an agency.
- **Users can carry direct rules** for exceptions.

### 6.4 Who can see what (default roles)

These are the defaults. Tenants can change them with custom roles and rules.

| Scope | Can see by default |
|---|---|
| **Platform** | Everything, across all tenants. |
| **Tenant** | Everything inside the tenant: assigned agencies and vendors, linked companies and their employees, templates, and all proposals, plans and enrollments. Nothing from other tenants. |
| **Agency** | Within the acting tenant: companies it works with; templates assigned to it or its parents; its own and its sub-agencies' proposals, plans and enrollments; employees eligible for or enrolled in its own plans. Never another agency's offers. |
| **Company** | Its own profile, every proposal it received, its plans, employees and enrollments, **across all tenants it's linked to**. |
| **Employee** | Their own profile and dependents, the plans offered to them and their own enrollments, across tenants. |
| **Vendor** | Its own vendor products, which it can edit. Enrollment data for its products comes later. |

### 6.5 Cross-tenant access

- **Through an assignment or link.**
  - An agency or vendor assigned to several tenants can work in each of them.
  - A company linked to several tenants can see all its links.
  - The user switches the acting tenant explicitly, and each tenant's data stays separate.
- **Through an explicit grant.** A permission rule whose subject is in another tenant.
  - It can only be created by the source tenant's owner or admin, or by the platform.
  - Every cross-tenant read is audited.
- **Tenants and agencies are never told** that a company, employee or proposal exists in another tenant.

---

## 7. Approvals

Some actions are too sensitive to take effect straight away. They create an **approval request**, which a **platform admin** must approve first. Approvals are owned by `approval-go`.

| Action | Requested by | Approved by |
|---|---|---|
| Linking a prospect to an existing company (tax ID match) | Company signer, after confirming | Platform admin |
| Merging duplicate companies, agencies or vendors | Anyone with the permission | Platform admin |
| *More will be added as they come up* | | |

- An approval request records the action type, the target, the data it carries, who requested it, the status (`pending`, `approved`, `rejected`, `expired`), the decision and the reason.
- The requesting service waits for `approval.decided` before applying the change.
- **Which actions need approval is configured, not hard-coded,** so more can be added later.

---

## 8. Contexts and branding

| Context | Example value | Used for |
|---|---|---|
| **Home** | `agency:A1` | Branding, the user's default navigation |
| **Acting** | `tenant:T2`, `agency:A1` | Authorization checks and data isolation |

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

`identity-go` exposes `GET /me/context`. It returns the user, their memberships, the current contexts and the **resolved branding**.

**Before login,** branding comes from the host: custom domain or subdomain → tenant → platform default.

---

## 9. Modeling rules

1. **Every record has an explicit isolation key.**
   - Tenant-scoped records (templates, proposals, plans, enrollments, link records) carry the tenant.
   - Company-owned records (employees, dependents) carry the company, and a tenant can read them only while its link to the company is active.
   - Platform registries are written only by the platform, or by a vendor for its own vendor products.
2. **Copy data at each hand-off.**
   - A proposal stores a copy of its template and the effective rates when it's sent.
   - A plan stores a copy of the accepted items.
   - Later changes never alter something already sent or accepted.
3. **Store overrides as changes only.** Each layer stores only what it changed, and the effective value is computed. Lock policies are checked on every write.
4. **Money is always an exact decimal.** A rate's total is always the sum of its components.
5. **Soft delete only.** History is kept, and deleting an organization revokes its memberships and rules.
6. **Encrypt sensitive personal data at rest.** It's masked by default and never logged.
7. **IDs are UUIDv7.**

---

## 10. Decisions so far

### Round 1

| # | Topic | Decision |
|---|---|---|
| 1 | Agency hierarchy | Parents see their sub-agencies' companies and proposals. Sub-agencies can use their parents' templates. |
| 2 | Company and agency | A company can work with several agencies. A signed proposal fixes that plan's agency of record. Agencies never see each other's offers. |
| 3 | A company in several tenants | Allowed. Only the company and the platform see across tenants. |
| 4 | Product overrides | Layered: vendor product → template → proposal. Some portions are locked. Details are settled while building. |
| 5 | Proposal scope | Agencies change editable rate portions and add-ons. Companies accept a selection, subject to product rules. |
| 6 | Prospects | The proposal collects onboarding data. Acceptance creates the company. |
| 7 | Renewals | Both: renew the plan, or start a new proposal. |
| 8 | Auto-enrollment | Runs once setup is complete, and for each new employee. Employees can change the result. |
| 9 | Vendor users | Yes, in the first version. |
| 10 | Custom roles | Yes, in the first version. |

### Round 2

| # | Topic | Decision |
|---|---|---|
| 1 | Withdrawal after signing | Controlled by a permission, depending on the parties' agreement. |
| 2 | Agency access to employees | Controlled by permissions. Sensitive fields need field-level permissions and are audited. |
| 3 | Employee list across tenants | One shared list per company. |
| 4 | Products in a proposal | The agency picks a subset of the template's products, and can change rates, add-ons, names and so on within the lock policy. |
| 5 | When employees can change elections | During enrollment windows, and after a qualifying life event. |
| 6 | Prospect tax ID matches | The company confirms, then a platform admin approves. Sensitive actions like this need platform approval. |
| 7 | Sub-agencies and tenants | They inherit their parent's tenants. |
| 8 | Plans in the same class | Allowed. Product rules decide whether an employee can hold both. |

### Round 3 — product structure

| # | Topic | Decision |
|---|---|---|
| 9 | Categories | Fixed two levels: class → type. |
| 10 | Attributes | Defined per class. |
| 11 | Variants | One product, with rate tables and eligibility rules. |
| 12 | Pricing | Flat per tier, age-banded, per unit of coverage, percentage of salary, plus extensible rating factors such as tobacco use. |
| 13 | Rate components | One global platform list. Each component has a default lock that a vendor product can adjust and a tenant can only tighten. |
| 14 | Coverage tiers | One platform list; each product picks its tiers. |
| 15 | Add-ons | Full products, attached to a parent. |
| 16 | Rate changes | Effective-dated versions, with history kept. |
| 17 | Product rules | Both: built-in rules in code (age bands, states, tobacco use, …), plus expressions that can override them or add extra conditions. |
| 18 | Catalog maintenance | Vendors edit their own vendor products directly. |

### Round 4

| # | Topic | Decision |
|---|---|---|
| 1 | Enrollments after withdrawal | Whoever withdraws chooses the termination date. Every enrollment ends on that date. |
| 2 | Vendor edits to rates in use | A rate version in use is read-only. Changes go into a new version. |
| 3 | Writing expressions | A visual builder that generates the expression, plus raw editing for advanced users. |

---

## 11. Open questions

None at the moment. New questions will be added here as they come up during the build.

---

## 12. Request walkthroughs

### 12.1 An agency associate lists their companies

1. The user logs in at `t1.example.com`. Home context `agency:A1`; acting context `tenant:T1, agency:A1`.
2. They call `GET /companies`. The gateway verifies the token. `authz-go` allows `company.read` with scope `own_and_descendants` and returns the scope filter.
3. `organization-flask` returns companies that work with A1 or its sub-agencies in T1.
4. The results show nothing about other agencies or other tenants. Branding: A1.

### 12.2 A company reviews two agencies' proposals

1. Company C1 works with A1 and A2 in T1. C1's admin sees both agencies' proposals.
2. They accept a selection from A1's proposal. Product rules pass, and a plan is created with A1 as agency of record.
3. A2 can still propose to C1. A2 never sees A1's proposal or plan. Product rules decide whether an employee can also enroll in A2's plan.

### 12.3 A prospect that already exists elsewhere

1. A1 sends a proposal to a prospect. The tax ID matches an existing company.
2. At signing, the signer is asked to confirm it's the same company. An approval request goes to a platform admin.
3. Once it's approved, T1 and A1 are linked to the existing company and the plan is created. A1 and T1 are never told the company already existed.

### 12.4 A new employee is auto-enrolled, then has a life event

1. HR adds employee E9. `member-flask` publishes `employee.created`.
2. `enrollment-flask` finds C1's plan with an auto-enrollment policy. `calc-engine-cpp` chooses products within the budget and the rules, and an enrollment is created with `source = auto`.
3. Months later E9 marries and reports the life event. Once it's approved, a special window opens just for E9. E9 changes to a tier that covers a spouse, and the new enrollment supersedes the old one.
