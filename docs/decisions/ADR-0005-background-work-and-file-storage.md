# ADR-0005: Background Work and Private File Storage

- Status: Accepted baseline.
- Date: 2026-12-29.

## Context

Credential delivery, email/WhatsApp callbacks, device synchronization, result ZIP/PDF generation, and notifications need retryable background work. The project has a limited initial infrastructure budget and should avoid premature infrastructure.

## Decision

Start with a PostgreSQL-backed job/outbox table inside the same database. Do not add Redis, a separate message broker, or a general event-sourcing platform initially.

A job/outbox record should include:
- job ID and version/type;
- school ID when tenant-scoped;
- safe resource IDs rather than arbitrary raw PII payloads;
- idempotency key with a database uniqueness constraint;
- status, attempts, next retry, lease/lock expiry;
- created/updated/completed timestamps;
- correlation and audit references.

Workers claim jobs safely using short transactions and PostgreSQL locking (for example FOR UPDATE SKIP LOCKED). The job runs in a fresh transaction and revalidates current tenant ownership, permission/eligibility and resource state before executing. Use bounded retries with backoff and a dead-letter/failure review state.

External side effects should be recorded through an outbox pattern when a business transaction must not commit without retaining the intent to send a message or generate an artifact. Do not build a generic event bus.

Use private S3-compatible object storage for student documents and generated result ZIP/PDF files. Use a local S3-compatible service for development/tests where required. Storage keys are random and do not encode student names, admission numbers or other PII. Every upload/download is authorized using tenant/resource checks, and signed URLs are short-lived.

For result exports:
- generate asynchronously;
- store one combined PDF per class/result package in the ZIP;
- exactly one student per PDF page;
- ZIP-only user download;
- record result-set version and export job;
- invalidate/replace the artifact only after an authorized result correction;
- do not make a public permanent URL.

## Deferred

Introduce Redis or another broker only when measured job volume, latency requirements or operational constraints show PostgreSQL jobs are no longer adequate. Record benchmarks and a new ADR before adding it.
