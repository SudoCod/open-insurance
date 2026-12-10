# 0009. Object storage: S3-compatible API

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, [0008](0008-database.md), [0010](0010-secrets.md)

## Context

Documents, proposal PDFs, census uploads, product media and backups need durable file storage that works on any cloud or on-premises.

## Decision

- **API:** all file storage goes through the **S3 API**.
- **Local development:** an S3-compatible server in Docker Compose. Before choosing one, check the license and maintenance status of MinIO, Garage and SeaweedFS.
- **Production:** any S3-compatible storage, whether a cloud provider's or self-hosted.
- **Ownership:** `document-rust` owns file metadata (in its PostgreSQL database) and access. Other services refer to files by document ID, never by bucket path.
- **Layout:** object keys are prefixed by tenant or company, for example `t/<tenant>/...` or `c/<company>/...`. Buckets are separated by purpose: documents, uploads, media, backups.
- **Access:** downloads use short-lived pre-signed URLs, issued only after an authorization check. Buckets are never public, except an optional bucket for public media.
- **Encryption:** server-side encryption is always on. Sensitive uploads such as census files are also encrypted by the application, with keys from OpenBao.

## Consequences

- No dependency on one provider's storage features.
- Upload scanning (malware, file type checks) is a follow-up for `document-rust`.

## Alternatives considered

| Option | Why not |
|---|---|
| A specific cloud's native storage | Ties the platform to one provider. |
| Files in the database or a shared volume | Scales poorly, and backups become harder. |
