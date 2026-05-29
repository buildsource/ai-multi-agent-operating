PYTHON ?= python

.PHONY: help install dev dev-backend dev-frontend lint test clean docker-up docker-down db-migrate db-upgrade

help:
	@echo "AI Multi-Agent OS - Development Commands"
	@echo "----------------------------------------"
	@echo "make install          Install all dependencies"
	@echo "make dev              Start development environment"
	@echo "make dev-backend      Start backend only"
	@echo "make dev-frontend     Start frontend only"
	@echo "make lint             Run linters"
	@echo "make test             Run tests"
	@echo "make clean            Clean build artifacts"
	@echo "make docker-up        Start Docker environment"
	@echo "make docker-down      Stop Docker environment"
	@echo "make db-migrate       Create new migration"
	@echo "make db-upgrade       Apply migrations"

install:
	cd backend && $(PYTHON) -m pip install -r requirements/dev.txt
	cd frontend && npm install

dev-backend:
	cd backend && $(PYTHON) -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev

dev:
	@echo "Starting both backend and frontend..."
	$(MAKE) dev-backend & $(MAKE) dev-frontend & wait

lint:
	cd backend && $(PYTHON) -m ruff check .
	cd backend && $(PYTHON) -m mypy app --ignore-missing-imports

test:
	cd backend && $(PYTHON) -m pytest -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".next" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".venv" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "venv" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "build" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

docker-up:
	docker compose up -d

docker-down:
	docker compose down

db-migrate:
	cd backend && alembic revision --autogenerate -m "$(msg)"

db-upgrade:
	cd backend && alembic upgrade head
