.PHONY: dev demo test build verify backend-test frontend-test
dev:
	@trap 'kill 0' EXIT; cd backend && ../.venv/bin/uvicorn app.main:app --reload & cd frontend && npm run dev
demo:
	./scripts/seed_demo.sh
	$(MAKE) dev
backend-test:
	cd backend && ../.venv/bin/ruff check app tests && ../.venv/bin/pytest -q
frontend-test:
	cd frontend && npm run lint && npm run typecheck && npm run test
test: backend-test frontend-test
build:
	cd frontend && npm run build
verify: test build
	cd frontend && npm run test:e2e
