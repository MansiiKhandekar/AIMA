.PHONY: dev-backend dev-frontend dev install migrate seed test lint

# ─── Development ─────────────────────────────────────────────────────────────
dev-backend:
	cd backend && .venv/Scripts/uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

dev:
	@echo "Start backend in one terminal: make dev-backend"
	@echo "Start frontend in another:    make dev-frontend"

# ─── Setup ───────────────────────────────────────────────────────────────────
install:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

# ─── Database ────────────────────────────────────────────────────────────────
migrate:
	cd backend && alembic upgrade head

migrate-create:
	cd backend && alembic revision --autogenerate -m "$(msg)"

seed:
	cd backend && python ../scripts/seed_watchlist.py

reset-db:
	cd backend && python ../scripts/reset_db.py

# ─── Testing ─────────────────────────────────────────────────────────────────
test:
	cd backend && pytest tests/ -v

test-agents:
	cd backend && pytest tests/test_agents/ -v

# ─── Linting ─────────────────────────────────────────────────────────────────
lint:
	cd backend && ruff check app/
	cd frontend && npm run lint
