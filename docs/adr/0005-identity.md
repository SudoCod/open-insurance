# 0005. Identity: built in-house in identity-go

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, core-model §3.2 and §8, [0006](0006-authorization.md), [0010](0010-secrets.md)

## Context

Users belong to several organizations and tenants, switch their acting context, and see branding from their home organization. The platform wants full control over these flows, and no per-user licensing costs.

## Decision

`identity-go` implements authentication itself, following open standards.

**Login methods in the first version:**

- **Email + password + MFA.**
  - Passwords are hashed with Argon2id and checked against a breached-password list.
  - MFA uses TOTP, with recovery codes.
  - Email verification and password reset use single-use, short-lived tokens.
- **Email one-time code.** Passwordless login with a short-lived code. Meant mainly for employees.
- **Passkeys (WebAuthn).** Can be used as the primary login or as a second factor.
- **Corporate SSO.** SAML 2.0 and OIDC federation, configured per company, agency or tenant, with just-in-time membership linking.

**Tokens:**

- `identity-go` acts as an **OpenID Connect provider** (authorization code + PKCE for browsers).
- **Access tokens** are short-lived (about 5–10 minutes), asymmetrically signed JWTs. Signing keys come from OpenBao and are rotated, and the public keys are published on a JWKS endpoint.
- **Refresh tokens** are rotated on every use, with reuse detection, and stored hashed.
- **Switching the acting context** issues a new access token for the new context.
- Services verify tokens locally using JWKS. The gateway does this first.

**Protection:** rate limiting and lockout on every login endpoint, bot protection on public forms, device and session management, and audit events for every authentication action.

**Libraries:** use well-reviewed libraries for the protocols, and never hand-roll them. Examples: an OIDC/OAuth2 server library, a WebAuthn library, a SAML library and an Argon2 implementation. The exact choices go in identity-go's stack ADR (T-025).

## Consequences

- **This is the most security-critical code in the platform.** It needs a threat model (STRIDE), dedicated security tests, and an external review or penetration test before production.
- More to build than Keycloak or Zitadel, in exchange for full control over multi-organization flows and branding.

## Alternatives considered

| Option | Why not |
|---|---|
| Keycloak / Zitadel | Mature, but modelling memberships, acting-context switching and per-organization branding on top of them is awkward. |
| Managed services (Auth0, Cognito, Firebase Auth) | Cost per user, vendor lock-in, and less control over multi-tenant flows. |
