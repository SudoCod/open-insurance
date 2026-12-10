# 0013. Hosting: Kubernetes, cloud-neutral

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, T-109

## Context

The platform should be able to run on any cloud or on-premises, without depending on one provider's managed services.

## Decision

- **Runtime:** **Kubernetes**, either managed or self-hosted. Every service ships as an OCI container image.
- **Packaging:** one **Helm** chart per service, plus an umbrella chart per environment, kept in `deploy/helm/`.
- **Stateful components** run through open-source operators:
  - CloudNativePG (PostgreSQL)
  - Strimzi (Kafka)
  - the Temporal Helm chart
  - OpenBao
  - Valkey
  - an S3-compatible store, or the cloud's S3-compatible storage
- **Ingress:** an ingress controller with **wildcard tenant subdomains** and custom domains, and TLS through cert-manager.
- **Local development:** Docker Compose (`deploy/compose/`) for the infrastructure, with services run directly or in containers.
- **Delivery:** GitOps (for example Argo CD or Flux), decided in T-109.

## Consequences

- We operate more components ourselves, in exchange for portability.
- Any provider-specific service has to be optional and placed behind an interface.

## Alternatives considered

| Option | Why not |
|---|---|
| Kubernetes plus one cloud's managed services | Less to operate, but locks the platform in. |
| Deciding later | Helm charts and operators affect how every service is built, so this is better decided now. |
