# Quickstart — 3D News Geo-Map

**Feature**: `001-3d-news-geomap` | **Date**: 2026-12-03

This is a run and validation guide. It proves the feature end to end without prescribing service or
controller internals. Architecture and schema details live in
[plan.md](./plan.md), [research.md](./research.md), and [data-model.md](./data-model.md).

## Prerequisites

- Docker Engine 24+ with Docker Compose v2
- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Node.js 22 and npm 10+
- API credentials:
  - Google Maps Geocoding API key
  - Optional LLM key for the RACCOON disambiguation tier
- A modern browser with WebGL2 (Chrome, Edge, Firefox, or Safari)

## 1. Configure Environment

Create `.env` at the repository root from `.env.example` and set:

```bash
DATABASE_URL=postgresql+asyncpg://geo:geo@localhost:5432/geo_news
REDIS_URL=redis://localhost:6379/0
GOOGLE_MAPS_API_KEY=replace-me
LLM_API_KEY=replace-me-optional
ADMIN_API_TOKEN=replace-with-a-long-random-token
NOMINATIM_BASE_URL=http://localhost:8080   # self-hosted profile, or the public instance
NOMINATIM_USER_AGENT=geo-news-dev/1.0 (ops@example.com)
MAP_STYLE_URL=https://tiles.openfreemap.org/styles/bright
```

Never commit `.env`. `ADMIN_API_TOKEN` is required for admin routes; the others are required for
ingestion.

## 2. Start the Stack

```bash
# Data services
docker compose -f infra/docker-compose.yml up -d postgres redis

# Optional: self-hosted Nominatim (heavier; only needed for the fallback path)
docker compose -f infra/docker-compose.yml --profile nominatim up -d nominatim
```

```bash
# Backend
cd backend
uv sync --all-extras
uv run playwright install chromium
uv run alembic upgrade head
uv run python scripts/seed_districts.py        # loads the 18 districts
uv run python scripts/seed_demo_data.py        # optional deterministic demo articles
uv run uvicorn geo_news.api.main:app --reload --port 8000
```

In separate terminals:

```bash
cd backend
uv run celery -A geo_news.tasks.celery_app worker -l info
uv run celery -A geo_news.tasks.celery_app beat -l info
```

```bash
# Frontend
cd frontend
npm ci
npm run dev        # http://localhost:5173
```

## 3. Validation Scenarios

### V1 — District seed and map shell (SC-001 baseline)

1. `curl http://localhost:8000/api/v1/districts` returns exactly 18 districts with English and
   Traditional Chinese names.
2. Open `http://localhost:5173`. The map opens fitted to Hong Kong, not a world view.
3. The accessible list at `/list` shows the same 18 districts.

**Expected**: 18 districts; map camera on Hong Kong; no markers if no articles are seeded.

### V2 — End-to-end ingestion from a fixture source

1. Add a demo source through the admin UI or `POST /api/v1/sources` with a bearer token.
2. `POST /api/v1/ingestion/runs` with that source's id.
3. Wait for the run to reach `succeeded` (poll `GET /api/v1/ingestion/runs` or watch the admin
   status view).
4. Open the map.

**Expected**: Markers appear on the districts named in the fixture articles; each marker's detail
panel lists the contributing articles with working source links (FR-014, SC-007).

### V3 — Bilingual extraction

1. Seed the English fixture (`Central and Western`, `Sham Shui Po`) and the Traditional Chinese
   fixture (`中西區`, `深水埗`).
2. Confirm markers appear on the same districts for both articles.
3. Search for `中西區` and for `Central and Western`; both center the district.

**Expected**: Both languages resolve to the correct districts (SC-012); search accepts either script
(FR-016).

### V4 — Ambiguity and failure handling

1. Seed an article with an ambiguous mention and a low-confidence context.
2. Confirm the mention is either resolved with context or left unresolved; it is never plotted on a
   guessed district (SC-006).
3. Force the geocoder to fail (point `GOOGLE_MAPS_API_KEY` at an invalid value and disable Nominatim
   in the test profile) and re-run ingestion.

**Expected**: The article is retained, the mention is marked failed and retried up to 3 times, and no
marker is created from a fallback coordinate (FR-023).

### V5 — Filters, search, and empty states

1. Apply the 24-hour preset; only recent markers remain and counts update.
2. Select one source and one topic; markers reflect the intersection.
3. Search a district name; the map centers on it.
4. Combine filters until no results remain.

**Expected**: Counts and legend update (FR-015); the empty-filter state offers **Reset filters**
(FR-018); the URL reflects the active filters and can be shared.

### V6 — Accessible list and keyboard flow (SC-008)

1. Navigate to `/list` with the keyboard only.
2. Filter by source and topic; open a district; open an article link; submit a report.
3. Run the axe scan in the Playwright suite.

**Expected**: Every map task is completable without the 3D canvas; focus is visible; no critical or
serious axe violations.

### V7 — Admin source lifecycle and failure isolation

1. Add a valid source; confirm it appears as active.
2. Trigger a run; confirm articles and markers appear.
3. Add a deliberately broken source; trigger runs for both.
4. Open source status.

**Expected**: The broken source shows `failing` with the last error and timestamp; the healthy source
still ingests and plots (SC-009); the admin **Run now** action queues a run (FR-020).

### V8 — Retention and reports

1. Insert an article older than the retention period; run the retention job.
2. Confirm it and its mentions disappear from the API and map.
3. Submit a correction report from the detail panel; confirm it appears as `open` in the database.

**Expected**: Retention removes stale content (FR-021); the report captures the reason and optional
article (FR-026).

## 4. Quality Gates

```bash
# Backend
cd backend
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest --cov=geo_news --cov-report=term-missing

# Frontend
cd frontend
npm run lint
npm run typecheck
npm run test
npm run build

# Contract + E2E (stack must be running)
cd backend && uv run schemathesis run http://localhost:8000/api/v1/openapi.json
cd frontend && npx playwright test
```

**Expected**: Zero lint/type errors; backend core-logic coverage ≥80%; schema conformance passes;
Playwright covers map, list, filters, admin, and reports; the production build succeeds.

## 5. Performance Checks

1. Run Lighthouse against the map route on a mid-range mobile profile.
2. Confirm LCP ≤2.5 s and INP ≤200 ms at p75.
3. Confirm the critical-path JS is ≤200 KB gzipped and the map chunk is lazy-loaded (≤600 KB target).
4. Load 1,000 seeded articles, rotate/zoom the map, and confirm ≥30 fps.

**Expected**: Budgets in plan.md §Performance Goals are met; regressions >10% block release per the
constitution.

## 6. Teardown

```bash
docker compose -f infra/docker-compose.yml down
docker compose -f infra/docker-compose.yml --profile nominatim down
```

## Troubleshooting

| Symptom | Check |
|---------|-------|
| Map is blank | WebGL2 enabled; `MAP_STYLE_URL` reachable; browser console for CORS/tile errors. |
| No markers after a run | Ingestion run errors; source domains; `hk_relevant` count; geocoder credentials. |
| Chinese articles produce no mentions | OpenCC/zh model installed; language detected as `zh_hant`; gazetteer aliases loaded. |
| Nominatim 403/429 | User-Agent set; ≤1 req/s; prefer the self-hosted profile. |
| Google errors | Billing enabled; Geocoding API enabled; key restricted to server IPs. |
| Playwright missing browser | `uv run playwright install chromium`. |
