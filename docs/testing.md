# Testing

`make verify` is the master local verification command. It runs Ruff over backend application/tests, all pytest unit and integration tests, TypeScript strict checking, Vitest component tests, the production Next.js build, and Playwright Chromium journeys.

Backend integration tests cover create/upload/analyze/retrieve and the deterministic demo improvement loop. Unit tests cover scoring bounds, penalties, provenance schemas, controlled mapping fit, and upload rejection. Browser tests cover the central judge journey and invalid upload behavior.

The suite uses its own SQLite database and never calls the NVIDIA API. External tests must carry the `live` marker and require explicit credentials.

