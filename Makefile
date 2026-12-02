.PHONY: install migrate seed api worker beat web test lint typecheck

install:
	cd backend && uv sync --extra dev
	cd frontend && npm ci

migrate:
	cd backend && uv run alembic upgrade head

seed:
	cd backend && uv run python scripts/seed_districts.py
	cd backend && uv run python scripts/seed_demo_data.py

api:
	cd backend && uv run uvicorn geo_news.api.main:app --reload --port 8000

worker:
	cd backend && uv run celery -A geo_news.tasks.celery_app worker -l info

beat:
	cd backend && uv run celery -A geo_news.tasks.celery_app beat -l info

web:
	cd frontend && npm run dev

test:
	cd backend && uv run pytest
	cd frontend && npm test

coverage:
	cd backend && uv run pytest \
		--cov=geo_news.ingestion.dedup \
		--cov=geo_news.ingestion.relevance \
		--cov=geo_news.ingestion.pipeline \
		--cov=geo_news.nlp.gazetteer \
		--cov=geo_news.nlp.extractor \
		--cov=geo_news.geocoding.resolver \
		--cov=geo_news.geocoding.cache \
		--cov=geo_news.geocoding.spatial \
		--cov=geo_news.services.markers \
		--cov=geo_news.services.articles \
		--cov=geo_news.domain.schemas \
		--cov=geo_news.domain.enums \
		--cov-report=term-missing --cov-fail-under=80

lint:
	cd backend && uv run ruff check .
	cd backend && uv run ruff format --check .
	cd frontend && npm run lint

typecheck:
	cd backend && uv run mypy src
	cd frontend && npm run typecheck
