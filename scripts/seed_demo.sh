#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../backend"
PYTHONPATH=. ../.venv/bin/python -c 'from app.services.demo import generate_demo_pdfs; print(generate_demo_pdfs())'
