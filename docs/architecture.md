# Architecture

AtlasProof is a two-service monorepo. Next.js owns the interaction layer; FastAPI owns documents, analysis, persistence, and graph projections. SQLAlchemy supports SQLite for local development and PostgreSQL for deployment.

The compiled LangGraph has explicit `extract_evidence → map_criteria → {challenge, consistency_check} → generate_strategy → calculate_readiness` state transitions. Challenge and consistency nodes run as safe parallel branches. Agent output uses Pydantic schemas. Persistence occurs only after the graph completes, preserving a coherent analysis snapshot.

The live provider interface exposes `complete` and `structured_complete`. NVIDIA is configured through environment variables, uses bounded retries/timeouts, and validates structured results. Demo mode selects a deterministic provider and dedicated fixture agents. The product never silently uses demo results for a live case.

The readiness engine separately computes coverage, mapping strength, provenance, diversity, gap penalties, and inconsistency penalties. Each component is returned to the UI. This is an evidence-quality heuristic, not an immigration decision model.

Graph projections connect Applicant → Evidence → Source and Criterion → Gap/Recommendation. Evidence nodes expose excerpts, model reasoning, confidence, and challenges.

## Security boundaries

Uploads are allowlisted and renamed; extraction never executes content. Raw bodies are excluded from application logs. Production requires authentication, authorization, malware scanning, encrypted durable blob storage, retention/deletion controls, rate limits, and a privacy review.

