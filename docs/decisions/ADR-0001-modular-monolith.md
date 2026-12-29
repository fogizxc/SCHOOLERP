# ADR-0001: Modular Monolith Baseline

- Status: Proposed; confirm with a small implementation spike.
- Date: 2026-12-29.

## Context
VidyaLedger has 12 role-based portals and shared domain workflows. The domain is relational and requires strong cross-module transactions (admissions, students, finance, examinations, attendance, HR). The product is being built by an AI coding agent and must avoid needless operational complexity.

## Decision
Start with one API deployment organized as a modular monolith, one PostgreSQL database, and one web application. Keep modules separated in code and enforce clear API/domain boundaries. Use background jobs for long-running or retryable tasks.

## Consequences
Positive:
- Easier transactions and consistent invariants.
- Simpler local development, deployment, logging, and testing.
- Shared authorization and audit implementation.
- Lower operational overhead.

Trade-offs:
- Module boundaries must be enforced by code review and tests.
- Some workloads may later justify separate workers or services.

## Explicit non-goals at this stage
No microservices, Kubernetes, Redis, event sourcing, CQRS, GraphQL, or service-per-panel architecture without measured evidence and a new ADR.
