# Technology Baseline — Official Source References

Checked: 2026-12-29. These references support the pinned starting versions in docs/architecture/architecture-baseline.md. Recheck release status and advisories when the lockfile is created.

| Component | Starting baseline | Official source |
|---|---|---|
| Node.js | 26.13.0 Active LTS | https://github.com/nodejs/Release and https://nodejs.org/en/about/previous-releases |
| pnpm | 12.31.0 | https://pnpm.io/blog/releases/12.31.0 and https://pnpm.io/installation |
| TypeScript | 7.1.2 | https://www.npmjs.com/package/typescript |
| React | 19.3 | https://react.dev/blog/2026/09/09/react-19-3 |
| Vite | 8.4.6 | https://vite.dev/releases and https://vite.dev/blog/announcing-vite8-4 |
| Fastify | 5.12.10 | https://github.com/fastify/fastify/releases/tag/v5.12.10 and https://www.npmjs.com/package/fastify |
| Better Auth | 1.7.32 | https://www.npmjs.com/package/better-auth and https://github.com/better-auth/better-auth/releases |
| Better Auth Fastify integration | Fastify integration guide | https://better-auth.com/docs/integrations/fastify |
| Better Auth Drizzle adapter | 1.7.32 (must match Better Auth) | https://www.npmjs.com/package/@better-auth/drizzle-adapter and https://better-auth.com/docs/adapters/drizzle |
| Tailwind CSS | 4.3.5 | https://www.npmjs.com/package/tailwindcss |
| Vitest | 5.1.2 | https://www.npmjs.com/package/vitest |
| Playwright | 1.66.1 | https://www.npmjs.com/package/@playwright/test |
| PostgreSQL | 18.7 | https://www.postgresql.org/docs/18/ and https://www.postgresql.org/support/versioning/ |
| Drizzle ORM | 0.45.4 stable | https://orm.drizzle.team/docs/latest-releases |
| Drizzle RLS | PostgreSQL RLS support | https://orm.drizzle.team/docs/rls |

## Compatibility notes

- Node.js 26 is Active LTS; production should use an LTS release, not the 27 alpha line.
- pnpm 12.31.0 was the current pnpm 12 release on 2026-12-29; do not retain the earlier 12.0.0 initial release pin. Recheck the latest stable 12.x patch and workspace lockfile compatibility when generating the lockfile.
- Fastify 5.12.10 is the minimum starting pin because it includes the December 2026 HTTP/2 stream-reset resource-exhaustion fix (CVE-2026-154395 / GHSA-7qrp-hgc9-5878) as well as earlier 5.12.9 fixes. Recheck later patched 5.x releases and the full dependency graph before lockfile creation.
- Better Auth and `@better-auth/drizzle-adapter` are both pinned to 1.7.32. If Email OTP sign-in is enabled, follow the 1.7.32 migration guidance replacing the Email OTP `verifyEmail` flow with `signIn.emailOtp`; test the exact flow actually selected.
- PostgreSQL 18.7 is a supported mature line. PostgreSQL 19.0 has been released, but the project deliberately starts on 18.7 rather than the just-released major line until the selected driver/ORM/auth integration has a proven compatibility matrix.
- Drizzle 0.45.4 is the stable line. The 1.0 line is a release candidate and is not selected for the first production foundation.
- Better Auth uses scrypt by default. Do not change its password hash implementation without a separately tested migration and a security review.
- Tailwind CSS 4.3.5, Vitest 5.1.2, and Playwright 1.66.1 are starting stable pins, not a compatibility guarantee. Validate the full peer graph against Node 26.13 and Vite 8.4.6 before lockfile creation.
- All direct and transitive versions must be resolved into the pnpm lockfile and scanned. This document is not a lockfile.
