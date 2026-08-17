# AtlasProof Agent Guide

AtlasProof turns professional documents into an explainable O-1A evidence workspace. It is an informational evidence-organizing tool, never an approval predictor or legal service.

## Architecture

- `frontend/`: Next.js App Router, TypeScript, Tailwind, React Flow, Recharts.
- `backend/`: FastAPI, SQLAlchemy, Pydantic, and a real LangGraph workflow.
- `demo/`: synthetic, watermarked source documents and deterministic fixtures.
- SQLite is the zero-setup default; PostgreSQL works through `DATABASE_URL`.

## Conventions

- Keep every extracted claim linked to a document and source excerpt.
- Keep O-1A criteria in application-controlled JSON; model output cannot alter it.
- Use typed API contracts and UUID identifiers.
- Do not log document bodies, secrets, or raw provider responses.
- Do not describe scores as approval odds or inconsistencies as fraud.

## Commands

- `make dev`: run API and UI.
- `make demo`: seed demo files/data and run both services.
- `make test`: backend and frontend unit tests.
- `make build`: production builds.
- `make verify`: lint, typecheck, tests, builds, and Playwright.

## Test requirements and definition of done

Any pipeline change requires backend tests; any primary interaction change requires a Playwright update. A change is done only when relevant tests and production builds pass, provenance remains intact, failure states remain safe, and demo mode works without external credentials.

## Prohibited shortcuts

No fabricated live results, hard-coded approval probability, orphaned evidence, decorative controls, secret commits, raw document logging, or bypassing LangGraph for the core analysis path.

## Demo mode

`DEMO_MODE=true` selects a deterministic provider and fictional applicant, Arjun Mehta. The first six documents expose a judging-completion gap and role/date discrepancies. Adding `Judging_Completion_Certificate.pdf` deterministically resolves the central gap and increases readiness.

