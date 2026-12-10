# 0010. Secrets and encryption keys: OpenBao

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, [0005](0005-identity.md), [0009](0009-object-storage.md)

## Context

Services need database credentials, token signing keys, field-encryption keys for SSNs and other sensitive data, and vendor SFTP and bank credentials. All of them must be rotatable and audited.

## Decision

- **Secrets manager:** **OpenBao** (the open-source fork of HashiCorp Vault), self-hosted.
- **Service authentication:** services authenticate to OpenBao with their **Kubernetes service account**. There are no static tokens.
- **Database credentials:** issued dynamically and short-lived where possible.
- **Field encryption:**
  - Sensitive fields (SSN, date of birth, bank account numbers) are encrypted with **envelope encryption** using OpenBao's **Transit** engine. Each field gets a data key, which is wrapped by a Transit key.
  - Keys can be rotated without re-encrypting everything at once.
  - Keys are separated per purpose. Per-tenant keys can be decided in member-flask's stack ADR.
- **Token signing keys** for `identity-go` are kept in OpenBao and rotated on a schedule.
- **Local development:** OpenBao in dev mode in Docker Compose. A seed script loads development secrets, and real secrets are never committed. Configuration files only point at secret paths.

## Consequences

- OpenBao must be highly available in production, because services can't start without it.
- `libs/python` and the other language libraries provide a small client for secrets and field encryption.

## Alternatives considered

| Option | Why not |
|---|---|
| A cloud provider's KMS and secrets manager | Ties the platform to one provider. |
| Kubernetes secrets + SOPS | No encryption-as-a-service, dynamic credentials or audit trail. |
