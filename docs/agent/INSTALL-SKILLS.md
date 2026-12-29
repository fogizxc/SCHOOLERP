# Install Curated Skills for Opus 5.6

These commands are for Claude Code. Run them in the Claude Code terminal/plugin interface. Do not paste them into application source code.

## 1. Ponytail — install and use

Upstream: https://github.com/DietrichGebert/ponytail  
Pinned revision reviewed: c01848810e995f356b91dfcf5d1d24fa8c5dda67  
License: MIT

Install:
~~~text
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
~~~

Use:
- /ponytail-review for a focused or whole-change review.
- /ponytail-audit for a repository audit.
- /ponytail-task-to-pr only when the task/branch/PR workflow is appropriate.

Ponytail is not permission to delete required security controls, tests, validation, accessibility, or error handling.

## 2. Superpowers — install and use

Upstream: https://github.com/obra/superpowers  
Pinned revision reviewed: 522986dabe61efd8bee711a6ffe30df679cf6195  
The repository README describes its Claude Code marketplace installation.

Install from the official Claude plugin marketplace:
~~~text
/plugin install superpowers@claude-plugins-official
~~~

Use relevant skills:
- test-driven-development
- systematic-debugging
- requesting-code-review
- verification-before-completion
- writing-plans for multi-step tasks

Do not force lengthy brainstorming/planning ceremonies onto a small, already-specified change. The repository implementation protocol is authoritative.

## 3. Trail of Bits security skills — install selectively

Upstream: https://github.com/trailofbits/skills  
Pinned revision reviewed: c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5  
Repository license: CC-BY-SA-4.0. Follow upstream license terms. Prefer installing from the upstream marketplace rather than copying source files into this repository.

Install marketplace:
~~~text
/plugin marketplace add trailofbits/skills
/plugin menu
~~~

Select only relevant plugins, where available:
- audit-context-building
- differential-review
- insecure-defaults
- static-analysis
- supply-chain
- agentic-actions-auditor

Do not install smart-contract-only, Rust-only, C/C++-only, or other irrelevant tools for this TypeScript/PostgreSQL application.

## 4. Anthropic frontend-design skill — optional for frontend work

Upstream: https://github.com/anthropics/skills/tree/main/skills/frontend-design

Use only when building or materially refining the React frontend. It must follow docs/design/design-handoff.md and the approved VidyaLedger visual direction. Do not allow it to replace the reference theme with a generic aesthetic.

## Installation verification

After installation:
1. Start a fresh Claude Code session.
2. Confirm the plugin/skills are listed and their instructions can be loaded.
3. Record the actual installed version/commit in docs/agent/skill-lock.md.
4. Confirm that skill advice does not conflict with AGENTS.md or the approved product invariants.

Skills are not a security control by themselves. Automated tests, code review, SAST, DAST, dependency scanning, and authorized penetration testing remain mandatory.
