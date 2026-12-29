# Contributing

## Before starting
- Read AGENTS.md, CLAUDE.md, product invariants, and the relevant workflow/permission specification.
- Create a focused branch for one vertical slice.
- Confirm the current test baseline.

## Development
- Write a failing test before non-trivial implementation.
- Implement the smallest complete behavior.
- Add/adjust database constraints and audit behavior where required.
- Run relevant unit, integration, typecheck, lint, and security tests.
- Update API contracts and docs.
- Review the full diff, not only changed lines.

## Pull requests
A PR must state:
- user-visible behavior;
- product invariant/workflow affected;
- data migrations and rollback considerations;
- authorization and tenant-isolation impact;
- tests run and actual results;
- security and privacy implications;
- remaining risks or deliberately deferred scope.

No PR may claim production readiness based only on UI or happy-path tests.
