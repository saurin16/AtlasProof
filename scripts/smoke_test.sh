#!/usr/bin/env bash
set -euo pipefail
curl --fail --silent http://localhost:8000/api/health
curl --fail --silent http://localhost:3000 >/dev/null

