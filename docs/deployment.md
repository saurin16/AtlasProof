# Deployment

## Docker

Copy `.env.example` to `.env`, then run:

```bash
docker compose up --build
```

The web app is on port 3000 and API/OpenAPI are on ports 8000 and 8000/docs.

## Render

1. Push the repository to a private Git provider.
2. In Render, create a Blueprint from `render.yaml`.
3. Set `NEXT_PUBLIC_API_URL` on the web service to the public API origin before building.
4. Set `CORS_ORIGINS` on the API to the public web origin.
5. For live AI, add `NVIDIA_API_KEY`, verify the base URL/model, and set `DEMO_MODE=false`. Keep demo mode enabled if the public judging experience must remain deterministic.
6. Use a persistent object store for uploads before accepting real documents. Render's ephemeral service disk is suitable only for this synthetic demo.
7. Verify `/api/health`, `/api/ready`, the demo flow, and CORS from the public origin.

## Production hardening gate

Do not accept real immigration evidence until authentication, per-case authorization, encrypted persistent document storage, malware scanning, deletion/retention controls, audit events, rate limiting, backups, and a privacy/legal review are complete.

