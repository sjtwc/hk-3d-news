# Validation Report

**Date**: 2026-12-03 | **Feature**: `001-3d-news-geomap`

## Executed

| Check | Command | Result |
|-------|---------|--------|
| Backend unit/contract tests | `cd backend && uv run pytest` | 42 passed, 2 skipped |
| Backend lint | `uv run ruff check .` | Passed |
| Backend format | `uv run ruff format --check .` | Passed |
| Backend types | `uv run mypy src` | Passed (65 files) |
| Frontend unit tests | `cd frontend && npm test` | 8 passed |
| Frontend type check | `npm run typecheck` | Passed |
| Frontend lint | `npm run lint` | Passed |
| Frontend build | `npm run build` | Passed |
| Bundle budget | initial 113.0 KB gzip; map chunk ≈397 KB gzip | Within budget |
| OpenAPI contract | `backend/tests/contract/test_map_api.py` | Passed |

## Executed Against PostGIS

| Check | Command | Result |
|-------|---------|--------|
| PostGIS migration | `alembic upgrade head` | Passed |
| District + demo seed | `seed_districts.py`, `seed_demo_data.py` | 18 districts, 3 articles |
| API smoke | `/districts`, `/markers`, `/meta`, `/sources`, `/reports` | 18 districts, 3 markers, 401 without token, 201 report |
| Integration suite | `RUN_INTEGRATION=1 pytest` | 4 passed |
| Live API perf | `RUN_PERF=1 pytest tests/perf` | 2 passed |
| Core coverage | core module set | 90% (≥80% gate) |

## Not Yet Executed

- **Playwright E2E/a11y** — the specs exist for map, filters, admin, and axe; they require the running
  frontend and backend (and a browser install).
- **Live Google/Nominatim/RACCOON calls** — require credentials. The adapters have deterministic
  fallbacks and unit coverage; live calls are intentionally excluded from the default test run.
- **spaCy transformer models** — the NLP extra is optional; the gazetteer path is always available and
  the spaCy path is lazily loaded.

## Manual Validation Recipe

Follow `specs/001-3d-news-geomap/quickstart.md` V1–V8:

1. Seed districts and demo data.
2. Open the map and confirm markers on Central and Western, Sham Shui Po, and Yau Tsim Mong.
3. Select a marker and open an article link.
4. Switch to `/list` and repeat with the keyboard.
5. Apply time/source/topic filters and search in EN/zh-Hant.
6. Trigger an admin ingestion run and a source failure.
7. Confirm the report dialog creates a report.
8. Run Lighthouse and the Playwright suites.

## Known Gaps

- District geometry in `backend/data/hk_districts.geojson` is a demo approximation; replace with
  DATA.GOV.HK boundaries before production.
- RACCOON integration currently uses the retrieval/constrained-output shape with a deterministic
  choice when no LLM key is configured; the full LLM prompt path remains a production follow-up.
