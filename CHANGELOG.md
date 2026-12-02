# Changelog

## 0.1.0 — 2026-12-03

### Added

- Hong Kong 3D news map feature (`001-3d-news-geomap`): spec, plan, research, data model, API
  contract, UI contract, quickstart, and 108-task breakdown.
- Python backend: FastAPI app, SQLAlchemy/PostGIS models, Alembic schema, district seed data,
  ingestion adapters (Open News, RSS, Playwright fallback), relevance/dedup pipeline, bilingual
  gazetteer + optional spaCy extraction, tiered geocoding (Google, Nominatim, RACCOON-style), marker
  aggregation, reports, source administration, Celery jobs, health/metrics.
- React frontend: MapLibre + Three.js 3D district markers, bilingual detail panel, time/source/topic
  filters, district search, accessible list view, admin source management, report dialog.
- Infrastructure: Docker Compose (PostGIS, Redis, API, worker, beat, web, optional Nominatim),
  Dockerfiles, Nginx, Prometheus alerts, CI/security workflows, Makefile.
- Quality gates: ruff/mypy/pytest (42 tests incl. PostGIS integration), ESLint/tsc/Vitest (8 tests), lazy-loaded map chunk
  within the recorded JS budget.

### Known limitations

- Seed district geometry is a demo approximation; replace with DATA.GOV.HK boundaries.
- RACCOON currently uses the retrieval/constrained-output shape with a deterministic fallback when
  no LLM key is configured.
- Live provider calls and Playwright E2E are not part of the default test run.
