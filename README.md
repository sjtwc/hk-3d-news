# HK 3D News Geo-Map

A Hong Kong-focused 3D news map. The system collects articles from a curated list of Hong Kong news
sources, extracts the districts they mention in English and Traditional Chinese, and plots the 18
official districts as extruded 3D markers on a MapLibre + Three.js map.

- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.0 async, Celery, PostgreSQL + PostGIS
- **Acquisition**: `open-news-api` and RSS first, Playwright fallback
- **NLP**: spaCy EN/zh-Hant with OpenCC alignment and a Hong Kong district/landmark gazetteer
- **Geocoding**: gazetteer → Google Geocoding API → Nominatim → RACCOON-style RAG disambiguation
- **Frontend**: React 19, TypeScript, Vite, MapLibre GL JS, Three.js
- **Queue**: Redis 7 + Celery

## Quickstart

```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up -d postgres redis

cd backend
uv sync --extra dev
uv run alembic upgrade head
uv run python scripts/seed_districts.py
uv run python scripts/seed_demo_data.py
uv run uvicorn geo_news.api.main:app --reload --port 8000
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. The API docs are at <http://localhost:8000/docs>.

## Quality Gates

```bash
cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy src && uv run pytest
cd frontend && npm run lint && npm run typecheck && npm test && npm run build
```

The frontend build enforces the constitution's performance budget: critical-path JS ≤200 KB gzip and
the lazy-loaded 3D map chunk ≤600 KB gzip.

## Repository Layout

```text
backend/    FastAPI API, ingestion pipeline, NLP, geocoding, Celery tasks, tests
frontend/   React SPA, MapLibre + Three.js map, filters, list view, admin, tests
infra/      Docker Compose, Dockerfiles, Nginx, optional Nominatim, Prometheus alerts
specs/      Spec Kit feature specification, plan, research, data model, contracts, tasks
```

## Important Notes

- The seeded district geometry in `backend/data/hk_districts.geojson` is a **demo approximation**.
  Replace it with the authoritative DATA.GOV.HK boundary dataset before production (research R5).
- Google geocode coordinates are cached for at most 30 days in line with the Google Maps Platform
  terms; persistent data uses the local district geometry and derived district IDs.
- Public Nominatim is limited to one request per second with an identifying User-Agent; use the
  optional self-hosted Compose profile at volume.
- `ADMIN_API_TOKEN` protects the admin routes. Public map viewing is anonymous.
- The app is Hong Kong-only by design: curated sources, 18 districts, and no open-web crawling.

## Documentation

- [Architecture](docs/architecture.md)
- [Operations](docs/operations.md)
- [Observability](docs/observability.md)
- [Dependencies](docs/dependencies.md)
- [Validation report](docs/validation-report.md)
- [Performance report](docs/performance-report.md)
- Feature spec: [specs/001-3d-news-geomap/spec.md](specs/001-3d-news-geomap/spec.md)
- Implementation plan: [specs/001-3d-news-geomap/plan.md](specs/001-3d-news-geomap/plan.md)
