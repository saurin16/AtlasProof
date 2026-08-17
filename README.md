# AtlasProof

**Turn scattered achievements into an evidence-backed immigration strategy.**

AtlasProof is an AI-powered evidence intelligence workspace initially focused on O-1A extraordinary-ability evidence preparation. It organizes professional documents, preserves source provenance, maps claims against controlled evidence categories, challenges weak support, finds potential contradictions, and recommends the most useful next evidence.

> AtlasProof organizes and evaluates evidence for informational purposes. It does not provide legal advice or predict immigration outcomes.

## Problem

Professional achievements live across resumes, employment letters, invitations, publications, award notices, and email. The hard part is often not the accomplishment—it is showing a coherent, independently supported record without losing context or missing a contradiction.

## Solution

AtlasProof turns each document into a source-linked evidence graph. Its deterministic Evidence Readiness Score explains coverage and evidence quality without claiming an approval probability. Add a missing source and the graph, gaps, actions, and score all update.

## Why this isn't a chatbot

Five agents run as explicit LangGraph nodes: an Evidence Investigator extracts claims; a Criteria Mapper reasons only against application-controlled categories; a Skeptical Adjudicator attacks weak mappings; a Consistency Auditor compares the record; and a Strategy Agent ranks next actions. A deterministic scoring engine—not an LLM—calculates readiness.

## Architecture

```mermaid
flowchart LR
    U[User] --> F[Next.js UI]
    F --> A[FastAPI]
    A --> D[Safe document extraction]
    D --> L[LangGraph]
    L --> E[Evidence Investigator]
    E --> C[Criteria Mapper]
    C --> S[Skeptical Adjudicator]
    C --> X[Consistency Auditor]
    S --> R[Strategy Agent]
    X --> R
    R --> SC[Deterministic readiness engine]
    SC --> DB[(PostgreSQL / SQLite)]
    DB --> G[Evidence graph]
    DB --> F
```

Every claim stores a document ID and source excerpt. O-1A category summaries live in `backend/app/knowledge/o1a_criteria.json` and cannot be modified by model output.

## Tech stack

- Next.js 16, React 19, TypeScript, Tailwind CSS, Framer Motion
- React Flow and Recharts
- FastAPI, Pydantic, SQLAlchemy, LangGraph
- PostgreSQL in production, SQLite locally
- Configurable NVIDIA OpenAI-compatible API provider
- Pytest, Vitest, Playwright, Ruff

## Demo

Requires Python 3.11+ and Node 20+.

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
cd frontend && npm install && cd ..
cp .env.example .env
make demo
```

Open `http://localhost:3000` and choose **Try Demo Case**. The six-document fictional case starts with invitation-only judging evidence. Choose **Add Missing Evidence** to add the synthetic completion certificate and rerun the same graph.

## NVIDIA AI and Demo Mode

In live mode, `NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, and `NVIDIA_MODEL` configure a retrying, timeout-bounded provider with Pydantic structured-response validation. With `DEMO_MODE=true`, the pipeline uses deterministic fictional inputs and needs no network or sponsor API. With demo mode off and no key, live analysis reports the provider as unavailable rather than fabricating results.

## Safety and privacy

Uploads use extension/MIME allowlists, randomized storage names, size limits, and deterministic extraction where possible. Document bodies and provider secrets are not logged. Authentication is intentionally omitted for hackathon stability; a public production deployment must add user authentication, per-case authorization, malware scanning, encrypted object storage, retention controls, and audited deletion.

## Testing

```bash
make test       # Ruff, pytest, TypeScript, Vitest
make build      # Next.js production build
make verify     # all above plus Playwright journeys
```

An external NVIDIA check can be added/run separately with `pytest -m live`; the normal suite never depends on it.

## Deployment

`docker compose up --build` runs both services. `render.yaml` provisions the two services and PostgreSQL on Render; see [deployment instructions](docs/deployment.md).

## Project structure

```text
backend/app/       API, agents, models, providers, scoring and extraction
backend/tests/     unit and integration tests
frontend/app/      landing, case workspace and manual upload flow
frontend/components/ dashboard and evidence graph
frontend/e2e/      Playwright primary journeys
demo/documents/    generated synthetic PDFs (gitignored)
docs/              architecture, demo, testing, deployment and judging notes
scripts/           seeding, smoke and verification helpers
```

## Future work

EB-1A and NIW pathway knowledge bases, secure applicant accounts, attorney collaboration, encrypted object storage, longitudinal memory, document OCR, and a reviewable case-summary export.
