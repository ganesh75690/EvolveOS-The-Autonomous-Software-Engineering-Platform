# EvolveOS Workspace Instructions

- Keep the repository organized as a production monorepo with `apps/web` and `apps/api`.
- Prefer clean architecture boundaries: domain, application, infrastructure, and API layers.
- Avoid placeholder implementations, TODOs, and mock-only logic unless the code is explicitly marked as an optional integration adapter.
- Keep changes type-safe, testable, and minimal while preserving production intent.
- Use the existing stack: Next.js, React, TypeScript, Tailwind CSS, FastAPI, Python, PostgreSQL, Redis, JWT, Docker, and GitHub Actions.
- When extending the platform, build one vertical slice at a time and validate the touched slice immediately.
