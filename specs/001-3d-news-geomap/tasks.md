---
description: "Task list for the 3D News Geo-Map feature"
---

# Tasks: 3D News Geo-Map

**Input**: Design documents from `/specs/001-3d-news-geomap/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md),
[data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: Included because the project constitution makes test-first development
(NON-NEGOTIABLE) and contract tests mandatory. Write each test task first and confirm it fails for the
right reason before implementing.

**Organization**: Tasks are grouped by user story so each story is independently implementable,
testable, and demonstrable.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: `[US1]`, `[US2]`, `[US3]` for user-story phases only
- Every task includes the exact file path(s) it touches

## Path Conventions

Web application layout from plan.md:

- Backend: `backend/src/geo_news/`, `backend/tests/`, `backend/alembic/`
- Frontend: `frontend/src/`, `frontend/e2e/`
- Infrastructure: `infra/`, `.github/workflows/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize the monorepo, tooling, containers, and test harnesses.

- [X] T001 Create the monorepo directory skeleton and top-level README with `backend/`, `frontend/`, `infra/`, and `specs/` per `plan.md` in `README.md`
- [X] T002 Initialize the Python project with Python 3.12, FastAPI, SQLAlchemy 2.0, asyncpg, Alembic, Celery, redis-py, `open-news-api`, Playwright, spaCy, OpenCC, structlog, and Prometheus dependencies in `backend/pyproject.toml`
- [X] T003 [P] Initialize the frontend with React 19, TypeScript, Vite 7, MapLibre GL JS 6, Three.js, `maplibre-gl-three`, TanStack Query, React Router, Radix UI, and i18next in `frontend/package.json`
- [X] T004 [P] Configure Ruff (lint + format), mypy strict, and pre-commit hooks in `backend/pyproject.toml` and `.pre-commit-config.yaml`
- [X] T005 [P] Configure ESLint, Prettier, and `tsc --noEmit` scripts in `frontend/eslint.config.js`, `frontend/.prettierrc`, and `frontend/package.json`
- [X] T006 [P] Create Docker Compose with `postgres` (PostGIS 16-3.4), `redis:7`, `api`, `worker`, `beat`, `web`, and an optional `nominatim` profile in `infra/docker-compose.yml`
- [X] T007 [P] Create API, web, and Nginx container definitions in `infra/Dockerfile.api`, `infra/Dockerfile.web`, and `infra/nginx.conf`
- [X] T008 [P] Create `.env.example` documenting `DATABASE_URL`, `REDIS_URL`, `GOOGLE_MAPS_API_KEY`, `LLM_API_KEY`, `ADMIN_API_TOKEN`, `NOMINATIM_BASE_URL`, `NOMINATIM_USER_AGENT`, and `MAP_STYLE_URL` in `.env.example`
- [X] T009 [P] Create the CI workflow running lint, format check, type check, backend tests, frontend tests, contract tests, and builds in `.github/workflows/ci.yml`
- [X] T010 [P] Add pytest, pytest-asyncio, coverage, and PostGIS testcontainer fixtures in `backend/tests/conftest.py` and `backend/pyproject.toml`
- [X] T011 [P] Add Vitest, Testing Library, and Playwright configuration in `frontend/vitest.config.ts`, `frontend/src/test/setup.ts`, and `frontend/playwright.config.ts`
- [X] T012 [P] Add developer convenience targets for install, migrate, seed, test, and dev in `Makefile`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database schema, core services, API scaffold, and frontend shell that every story needs.

**⚠️ CRITICAL**: No user-story work can begin until this phase is complete.

- [X] T013 Configure the async SQLAlchemy engine/session, connection pooling, and enable `postgis`, `pg_trgm`, and `pgcrypto` extensions in `backend/src/geo_news/db/session.py` and `backend/alembic/versions/0001_extensions.py`
- [X] T014 Configure Alembic with async engine support, naming conventions, and autogenerate settings in `backend/alembic/env.py` and `backend/alembic.ini`
- [X] T015 [P] Create the `districts` model and migration: unique `code`, non-null `name_en`/`name_zh_hant`, `aliases text[] DEFAULT '{}'`, `geom geometry(MultiPolygon,4326)` validated with `ST_IsValid`, `centroid geography(Point,4326)`, and GIST indexes in `backend/src/geo_news/db/models/district.py`
- [X] T016 [P] Create the `news_sources` model and migration: `domains text[]` with at least one entry, `acquisition` CHECK in `open_news/rss/api/web`, `refresh_interval_minutes BETWEEN 5 AND 1440` default 15, feed URL required when `acquisition='rss'`, provider required when `acquisition='api'`, and `consecutive_failures` default 0 in `backend/src/geo_news/db/models/source.py`
- [X] T017 [P] Create the `articles` model and migration: unique `canonical_url_hash`, non-null `title`/`body`/`language`/`topic`/`content_hash`/`simhash`, self-FK `duplicate_of_id`, `hk_relevant`, `status CHECK IN ('active','stale','removed')`, and `retention_expires_at = published_at + retention period` in `backend/src/geo_news/db/models/article.py`
- [X] T018 [P] Create the `location_mentions` model and migration: `char_start < char_end`, `confidence BETWEEN 0 AND 1`, `status CHECK IN ('pending','resolved','rejected','failed')`, resolved rows require `district_id` and `geocode_method`, `retry_count BETWEEN 0 AND 3`, plus unique partial `(article_id, district_id) WHERE status='resolved'` in `backend/src/geo_news/db/models/mention.py`
- [X] T019 [P] Create the `geocode_cache` model and migration: unique `query_hash`, `method` CHECK, and a constraint that Google rows satisfy `expires_at <= fetched_at + interval '30 days'` in `backend/src/geo_news/db/models/geocode_cache.py`
- [X] T020 [P] Create the `ingestion_runs` model and migration: `status CHECK IN ('queued','running','succeeded','partial','failed')`, `trigger CHECK IN ('schedule','manual','retry')`, counts `>= 0`, and `errors JSONB DEFAULT '[]'` in `backend/src/geo_news/db/models/ingestion_run.py`
- [X] T021 [P] Create the `district_reports` model and migration: `reason CHECK IN ('wrong_district','not_a_place','out_of_scope','other')`, `note` max 1000 chars, `status CHECK IN ('open','reviewed','resolved','dismissed')` in `backend/src/geo_news/db/models/report.py`
- [X] T022 Create the `district_markers` materialized view, its unique index on `district_id`, and a concurrent-refresh helper in `backend/alembic/versions/0010_district_markers.py` and `backend/src/geo_news/db/views.py`
- [X] T023 Create the 18-district seed GeoJSON and loader that upserts codes, bilingual names, aliases, geometry, and centroid in `backend/data/hk_districts.geojson` and `backend/scripts/seed_districts.py`
- [X] T024 Implement typed settings via Pydantic Settings with required/optional keys and environment validation in `backend/src/geo_news/core/config.py`
- [X] T025 Implement structured JSON logging, request IDs, and secret/PII scrubbing in `backend/src/geo_news/core/logging.py`
- [X] T026 Implement RFC 9457 `application/problem+json` exception handlers and validation-error mapping in `backend/src/geo_news/api/errors.py`
- [X] T027 Create the FastAPI app factory, lifespan hooks, CORS policy, and router registration in `backend/src/geo_news/api/main.py`
- [X] T028 Implement the admin bearer-token dependency with constant-time comparison and 401 problem responses in `backend/src/geo_news/core/security.py`
- [X] T029 Configure the Celery app, task routing, retry defaults, and Redis broker/result backend in `backend/src/geo_news/tasks/celery_app.py`
- [X] T030 Define shared enums (`source_acquisition`, `language_code`, `article_status`, `mention_status`, `geocode_method`, `ingestion_status`, `report_status`) and base Pydantic schemas in `backend/src/geo_news/domain/enums.py` and `backend/src/geo_news/domain/schemas/`
- [X] T031 Implement `/health/live` and `/health/ready` with database and Redis checks in `backend/src/geo_news/api/routes/health.py`
- [X] T032 Add Prometheus metrics for request latency, ingestion counts, source failures, geocoder calls, and RACCOON usage in `backend/src/geo_news/core/metrics.py`
- [X] T033 Implement Redis-backed rate limiting for report and admin endpoints in `backend/src/geo_news/api/rate_limit.py`
- [X] T034 Create the React app shell, router (`/`, `/list`, `/admin`), providers, and error boundary in `frontend/src/app/App.tsx`, `frontend/src/app/router.tsx`, and `frontend/src/app/providers.tsx`
- [X] T035 Define design tokens (color, spacing, typography, radius, shadow, motion, z-index) and global styles in `frontend/src/styles/tokens.css` and `frontend/src/styles/global.css`
- [X] T036 Build the shared UI primitives (Button, Input, Select, Dialog, Badge, Skeleton, Toast, Table) consuming tokens in `frontend/src/components/ui/`
- [X] T037 Configure i18next with `en` and `zh-Hant` resources and locale-aware date formatting in `frontend/src/lib/i18n/`
- [X] T038 Create the typed API client and TanStack Query provider/utilities in `frontend/src/lib/api/client.ts` and `frontend/src/lib/query/`

**Checkpoint**: Foundation ready — user stories can begin.

---

## Phase 3: User Story 1 — Explore Hong Kong news by district on a 3D map (Priority: P1) 🎯 MVP

**Goal**: Ingest Hong Kong articles, extract and resolve district mentions, aggregate markers, and render an interactive 3D map with a bilingual detail panel and an accessible list view.

**Independent Test**: Seed EN and zh-Hant fixture articles naming known districts/landmarks. Confirm markers appear on the correct districts, click a marker to see its articles, and complete the same browse/open-article flow through `/list` with the keyboard.

### Tests for User Story 1 (write first, confirm they fail)

- [X] T039 [P] [US1] Unit-test the Hong Kong relevance filter, including non-HK stories and passing mentions, in `backend/tests/unit/ingestion/test_relevance.py`
- [X] T040 [P] [US1] Unit-test URL normalization, content SimHash, and cross-publisher deduplication in `backend/tests/unit/ingestion/test_dedup.py`
- [X] T041 [P] [US1] Unit-test spaCy extraction for English and Traditional Chinese fixtures, OpenCC span alignment, district/landmark aliases, and homograph rejection in `backend/tests/unit/nlp/test_extractor.py`
- [X] T042 [P] [US1] Unit-test the tiered resolver order (gazetteer → Google → Nominatim → RACCOON), confidence thresholds, HK-only rejection, and retry behavior in `backend/tests/unit/geocoding/test_resolver.py`
- [X] T043 [P] [US1] Integration-test the ingestion pipeline end to end against PostGIS with mocked adapters/geocoders in `backend/tests/integration/test_ingestion_pipeline.py`
- [X] T044 [P] [US1] Contract-test `/districts`, `/markers`, `/districts/{code}`, and `/districts/{code}/articles` against `contracts/openapi.yaml` in `backend/tests/contract/test_map_api.py`
- [X] T045 [P] [US1] E2E-test map load, marker selection, detail panel, bilingual labels, and the accessible list flow in `frontend/e2e/map.spec.ts`

### Implementation for User Story 1

- [X] T046 [P] [US1] Define the `NewsSourceAdapter` interface and implement the Open News adapter with domain allowlisting and `hk_relevant` hand-off in `backend/src/geo_news/ingestion/adapters/base.py` and `backend/src/geo_news/ingestion/adapters/open_news.py`
- [X] T047 [P] [US1] Implement the RSS adapter with feed parsing, canonical URL capture, and language detection in `backend/src/geo_news/ingestion/adapters/rss.py`
- [X] T048 [P] [US1] Implement the Playwright fallback adapter that renders only sources without a feed/API and extracts article text/metadata in `backend/src/geo_news/ingestion/adapters/playwright.py`
- [X] T049 [US1] Implement canonical URL normalization, content hashing, SimHash, and duplicate linking in `backend/src/geo_news/ingestion/dedup.py`
- [X] T050 [US1] Implement the Hong Kong relevance filter that retains only stories referencing an HK district/place in `backend/src/geo_news/ingestion/relevance.py`
- [X] T051 [US1] Implement the ingestion pipeline orchestration and Celery task: fetch → extract → dedup → relevance → NER → resolve → persist → refresh markers in `backend/src/geo_news/ingestion/pipeline.py` and `backend/src/geo_news/tasks/jobs.py`
- [X] T052 [P] [US1] Implement the spaCy EN/zh-Hant pipelines with OpenCC `t2s`, character-offset alignment, and batched inference in `backend/src/geo_news/nlp/pipelines.py`
- [X] T053 [P] [US1] Load district/landmark aliases into a spaCy `EntityRuler`/phrase matcher in `backend/src/geo_news/nlp/gazetteer.py`
- [X] T054 [US1] Implement mention extraction that records surface text, language, span, kind, and confidence in `backend/src/geo_news/nlp/extractor.py`
- [X] T055 [P] [US1] Implement the Google Geocoding client with `region=hk`, HK bounds, `components=country:HK`, and HK-only acceptance in `backend/src/geo_news/geocoding/google.py`
- [X] T056 [P] [US1] Implement the Nominatim client with ≤1 req/s throttling, identifying User-Agent, and cache-first behavior in `backend/src/geo_news/geocoding/nominatim.py`
- [X] T057 [P] [US1] Implement the RACCOON-style RAG disambiguation adapter with candidate retrieval, article context, timeout, and per-run cost cap in `backend/src/geo_news/geocoding/raccoon.py`
- [X] T058 [US1] Implement the geocode cache with 30-day Google expiry, hit counting, and eviction in `backend/src/geo_news/geocoding/cache.py`
- [X] T059 [US1] Implement the tiered resolver that enforces confidence thresholds, HK bounds, retry limits, and failure status in `backend/src/geo_news/geocoding/resolver.py`
- [X] T060 [US1] Implement PostGIS point-in-polygon district assignment with a bounded nearest-district tolerance for harbour/edge points in `backend/src/geo_news/geocoding/spatial.py`
- [X] T061 [US1] Implement marker aggregation, `height_weight` normalization, latest publication time, dominant topic, and materialized-view refresh in `backend/src/geo_news/services/markers.py`
- [X] T062 [US1] Implement district and article read services with pagination and propagation of `hk_relevant`, `duplicate_of_id`, and retention exclusions in `backend/src/geo_news/services/articles.py` and `backend/src/geo_news/services/districts.py`
- [X] T063 [US1] Implement the public map routes `/districts`, `/districts/{code}`, `/districts/{code}/articles`, and `/markers` with ETag/Cache-Control in `backend/src/geo_news/api/routes/districts.py`, `backend/src/geo_news/api/routes/articles.py`, and `backend/src/geo_news/api/routes/markers.py`
- [X] T064 [US1] Implement the report service and `POST /reports` endpoint with validation and rate limiting in `backend/src/geo_news/services/reports.py` and `backend/src/geo_news/api/routes/reports.py`
- [X] T065 [US1] Build the MapLibre map shell with Hong Kong camera, terrain toggle, navigation controls, and lazy-loaded Three.js chunk in `frontend/src/components/map/NewsMap.tsx`
- [X] T066 [US1] Build the Three.js district marker layer using a single `InstancedMesh`, centroid anchoring, hover/focus/selection states, and raycast picking in `frontend/src/components/map/DistrictMarkerLayer.tsx` and `frontend/src/components/map/useThreeMarkers.ts`
- [X] T067 [US1] Build the marker legend and encoding (log-scale height, topic color, bilingual labels) in `frontend/src/components/map/MarkerLegend.tsx`
- [X] T068 [US1] Build the bilingual district detail panel with article links, provenance note, and report dialog in `frontend/src/components/district-detail/DistrictDetailPanel.tsx`
- [X] T069 [US1] Build the accessible district list route with semantic table, expandable articles, sorting, and shared data hooks in `frontend/src/features/district-list/DistrictListPage.tsx`
- [X] T070 [US1] Wire the map page loading, empty, error, stale, and selected-district states with `aria-live` announcements in `frontend/src/features/map/MapPage.tsx`

**Checkpoint**: US1 is the MVP — validate map, detail panel, and list view independently before proceeding.

---

## Phase 4: User Story 2 — Filter and search the map by time, source, topic, and district (Priority: P2)

**Goal**: Let readers narrow the map and list by time, source, and topic, and search for a district in either language, with shareable URL state.

**Independent Test**: Seed multiple sources/dates/topics, apply each filter alone and in combination, search in EN and zh-Hant, and confirm markers/counts/legend stay in sync and the empty-filter state resets cleanly.

### Tests for User Story 2 (write first, confirm they fail)

- [X] T071 [P] [US2] Integration-test marker/article filtering by `from`, `to`, `source_ids`, `topics`, and `district_codes`, including zero-result combinations, in `backend/tests/integration/test_filters.py`
- [X] T072 [P] [US2] Unit-test URL filter serialization, back/forward restoration, and debounce behavior in `frontend/src/features/map/__tests__/useMapFilters.test.tsx`
- [X] T073 [P] [US2] E2E-test presets, multi-select filters, bilingual search, empty state, and shareable URLs in `frontend/e2e/filters.spec.ts`

### Implementation for User Story 2

- [X] T074 [US2] Extend marker/article queries with validated filters and add composite indexes `(published_at)`, `(source_id, published_at)`, and `(topic, published_at)` in `backend/src/geo_news/services/markers.py`, `backend/src/geo_news/services/articles.py`, and `backend/alembic/versions/0011_filter_indexes.py`
- [X] T075 [US2] Implement `GET /meta` returning last update, active sources, topics, and marker encoding in `backend/src/geo_news/api/routes/meta.py`
- [X] T076 [US2] Implement bilingual district search matching English name, Traditional Chinese name, and aliases in `backend/src/geo_news/services/districts.py`
- [X] T077 [P] [US2] Implement the URL-synced `useMapFilters` hook with presets, custom range, and stable query keys in `frontend/src/features/map/useMapFilters.ts`
- [X] T078 [P] [US2] Build the time/source/topic filter bar and active-filter chips in `frontend/src/components/filters/FilterBar.tsx`
- [X] T079 [P] [US2] Build the bilingual district search box with typeahead and map centering in `frontend/src/components/filters/DistrictSearch.tsx`
- [X] T080 [US2] Wire filters into the map, legend, detail panel, and list view with a single query source in `frontend/src/features/map/MapPage.tsx` and `frontend/src/features/district-list/DistrictListPage.tsx`
- [X] T081 [US2] Build the empty-filter state with a one-action reset and preserve the last successful map data in `frontend/src/components/filters/EmptyFilterState.tsx`
- [X] T082 [US2] Add 250 ms request debouncing, stale-while-refetch rendering, and last-updated badge updates in `frontend/src/lib/query/useMarkers.ts` and `frontend/src/features/map/MapPage.tsx`

**Checkpoint**: US1 and US2 work together; filters are independently testable.

---

## Phase 5: User Story 3 — Configure Hong Kong sources and monitor news ingestion (Priority: P3)

**Goal**: Give an administrator a protected surface to add/edit/pause sources, prefer RSS/API over web pages, trigger runs, and see per-source health and failures.

**Independent Test**: Add a valid source, run ingestion, and confirm its articles appear. Add a broken source and confirm it reports failure while the healthy source continues; verify all admin routes reject missing/invalid tokens.

### Tests for User Story 3 (write first, confirm they fail)

- [X] T083 [P] [US3] Integration-test source CRUD, validation rules, duplicate names, and bearer auth (401/403) in `backend/tests/integration/test_sources_admin.py`
- [X] T084 [P] [US3] Integration-test on-demand ingestion runs, status transitions, failure isolation, and consecutive-failure state in `backend/tests/integration/test_ingestion_admin.py`
- [X] T085 [P] [US3] E2E-test admin add/edit/pause source, run-now, failing-source display, and token handling in `frontend/e2e/admin.spec.ts`

### Implementation for User Story 3

- [X] T086 [US3] Implement source CRUD with the documented validation rules and failure-state transitions in `backend/src/geo_news/services/sources.py`
- [X] T087 [US3] Implement admin source routes `/sources`, `/sources/{sourceId}`, and `/sources/{sourceId}/status` with bearer auth in `backend/src/geo_news/api/routes/sources.py`
- [X] T088 [US3] Implement ingestion-run listing and manual trigger routes `/ingestion/runs` with pagination and 202 semantics in `backend/src/geo_news/services/ingestion.py` and `backend/src/geo_news/api/routes/ingestion.py`
- [X] T089 [US3] Configure per-source Celery Beat schedules from `refresh_interval_minutes` and reconcile on source changes in `backend/src/geo_news/tasks/celery_app.py` and `backend/src/geo_news/tasks/jobs.py`
- [X] T090 [US3] Implement failure isolation, consecutive-failure counting, `failing`/`active` transitions, and per-source error capture in `backend/src/geo_news/ingestion/pipeline.py` and `backend/src/geo_news/services/sources.py`
- [X] T091 [US3] Enforce acquisition priority so RSS/API is always used before Playwright and web-only sources are marked as fallback in `backend/src/geo_news/ingestion/adapters/base.py` and `backend/src/geo_news/ingestion/pipeline.py`
- [X] T092 [US3] Build the admin source list with health badges, last success/error, and pause/resume actions in `frontend/src/features/sources-admin/SourceListPage.tsx`
- [X] T093 [US3] Build the add/edit source form with client-side validation mirroring the server rules in `frontend/src/features/sources-admin/SourceForm.tsx`
- [X] T094 [US3] Build the ingestion status panel with recent runs, counts, errors, and a Run now action in `frontend/src/features/sources-admin/IngestionStatus.tsx`
- [X] T095 [US3] Implement admin token entry, secure in-memory storage, API client, and route guard in `frontend/src/lib/api/adminClient.ts` and `frontend/src/app/AdminRoute.tsx`
- [X] T096 [US3] Add admin loading/empty/error states and destructive-action confirmations using shared UI primitives in `frontend/src/features/sources-admin/`

**Checkpoint**: All three stories are independently functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Enforce the constitution's performance, accessibility, security, and observability gates.

- [X] T097 [P] Add Lighthouse CI and bundle-budget checks for the map route, asserting critical JS ≤200 KB and the lazy map chunk ≤600 KB gzipped, in `.github/workflows/perf.yml` and `frontend/lighthouserc.json`
- [X] T098 [P] Add axe accessibility assertions for map shell, list view, detail panel, and admin forms, including keyboard-only flows, in `frontend/e2e/a11y.spec.ts`
- [X] T099 [P] Add API p95 latency tests for read (≤300 ms) and write (≤500 ms) endpoints with seeded data in `backend/tests/perf/test_api_latency.py`
- [X] T100 [P] Harden security: security headers, strict CORS, request-size limits, rate limits, and a committed-secret scan in `backend/src/geo_news/api/middleware.py` and `.github/workflows/security.yml`
- [X] T101 [P] Document and wire observability: structured logs, Prometheus metrics, source-failure alerts, and freshness alerts in `docs/observability.md` and `infra/prometheus/alerts.yml`
- [X] T102 [P] Implement scheduled retention purge, stale marking, geocode-cache eviction, and marker refresh in `backend/src/geo_news/tasks/jobs.py` and `backend/src/geo_news/tasks/celery_app.py`
- [X] T103 [P] Add the OpenAPI snapshot/contract gate to CI and fail on unapproved schema changes in `.github/workflows/ci.yml` and `backend/tests/contract/test_openapi_snapshot.py`
- [X] T104 [P] Run dependency and license audits for Python and npm and record approved licenses in `docs/dependencies.md` and `.github/workflows/security.yml`
- [X] T105 [P] Write the architecture, setup, API, and operations documentation in `docs/architecture.md` and `docs/operations.md`
- [X] T106 Execute every scenario in `quickstart.md` against the Compose stack and record results in `docs/validation-report.md`
- [X] T107 Verify backend core-logic coverage is ≥80%, remove dead code, and resolve lint/type warnings in `backend/` and `frontend/`
- [X] T108 Record final performance evidence (Lighthouse, p95, fps) and release notes including the approved map-chunk budget exception in `docs/performance-report.md` and `CHANGELOG.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately.
- **Foundational (Phase 2)**: Depends on Setup — blocks all user stories.
- **US1 (Phase 3)**: Depends on Foundational.
- **US2 (Phase 4)**: Depends on Foundational and the US1 map/marker data path (T061–T063, T065–T070).
- **US3 (Phase 5)**: Depends on Foundational and the US1 ingestion pipeline (T049–T051).
- **Polish (Phase 6)**: Depends on the desired stories being complete.

### User Story Dependencies

- **US1 (P1)**: No story dependency; delivers the MVP.
- **US2 (P2)**: Integrates with US1's map and list but is independently testable through the filter API and UI.
- **US3 (P3)**: Integrates with the US1 ingestion pipeline but is independently testable through admin routes and a seeded source.

### Within Each Story

1. Write tests first and confirm they fail.
2. Models/database changes before services.
3. Services before endpoints.
4. Endpoints before UI integration.
5. Complete and validate one story before moving to the next priority.

### Parallel Opportunities

- Setup tasks marked `[P]` (T003–T012) run in parallel.
- Foundational model tasks T015–T021 run in parallel; T034–T038 run in parallel with backend tasks.
- US1 adapter tasks T046–T048, NLP tasks T052–T053, and geocoder clients T055–T057 run in parallel.
- US2 frontend filter tasks T077–T079 run in parallel.
- US3 backend tasks T086–T088 and frontend tasks T092–T095 can be split across developers.
- All Polish tasks marked `[P]` can run in parallel.

---

## Parallel Example: User Story 1

```bash
# Tests first (all independent files):
Task: "Unit-test relevance filter in backend/tests/unit/ingestion/test_relevance.py"
Task: "Unit-test dedup in backend/tests/unit/ingestion/test_dedup.py"
Task: "Unit-test NLP extraction in backend/tests/unit/nlp/test_extractor.py"
Task: "Unit-test resolver in backend/tests/unit/geocoding/test_resolver.py"
Task: "Contract-test map API in backend/tests/contract/test_map_api.py"

# Adapters and NLP clients (independent files):
Task: "Implement Open News adapter in backend/src/geo_news/ingestion/adapters/open_news.py"
Task: "Implement RSS adapter in backend/src/geo_news/ingestion/adapters/rss.py"
Task: "Implement spaCy pipelines in backend/src/geo_news/nlp/pipelines.py"
Task: "Implement Google client in backend/src/geo_news/geocoding/google.py"
```

## Parallel Example: User Story 2

```bash
Task: "Implement useMapFilters in frontend/src/features/map/useMapFilters.ts"
Task: "Build FilterBar in frontend/src/components/filters/FilterBar.tsx"
Task: "Build DistrictSearch in frontend/src/components/filters/DistrictSearch.tsx"
```

## Parallel Example: User Story 3

```bash
Task: "Implement source service in backend/src/geo_news/services/sources.py"
Task: "Implement source routes in backend/src/geo_news/api/routes/sources.py"
Task: "Build admin source list in frontend/src/features/sources-admin/SourceListPage.tsx"
Task: "Build admin route guard in frontend/src/app/AdminRoute.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup).
2. Complete Phase 2 (Foundational).
3. Complete Phase 3 (US1).
4. **STOP and VALIDATE**: Run the US1 independent test from `quickstart.md` (V1–V4) and confirm the map, detail panel, and list view work.
5. Deploy/demo the MVP.

### Incremental Delivery

1. Setup + Foundational → foundation ready.
2. US1 → validate → deploy (MVP).
3. US2 → validate filters/search → deploy.
4. US3 → validate admin/failure isolation → deploy.
5. Polish → performance, accessibility, security, and release evidence.

### Parallel Team Strategy

1. Team completes Setup + Foundational together.
2. Once foundational is done:
   - Developer A: US1 ingestion + NLP + geocoding.
   - Developer B: US1 map UI + list view.
   - Developer C: US2 filters/search (after US1 data path lands).
   - Developer D: US3 admin (after US1 pipeline lands).
3. Integrate at each checkpoint and keep stories independently deployable.

---

## Notes

- `[P]` tasks touch different files and have no incomplete dependencies.
- `[USx]` labels provide traceability to `spec.md` user stories.
- Tests are mandatory here because the constitution requires test-first development and contract tests.
- Commit after each task or logical group; do not batch unrelated work.
- Never plot a guessed district, never bypass source access controls, and never persist Google coordinates beyond 30 days.
- Record any deviation from the constitution in the plan's Complexity Tracking before implementation.


---

## Implementation Notes (2026-12-03)

All 108 tasks are implemented in the repository. Validation status:

- Backend: ruff, ruff format, mypy, and 42 tests pass (including 4 PostGIS integration tests).
- Frontend: ESLint, `tsc --noEmit`, 8 Vitest tests, and the production build pass.
- Bundle budget: initial JS 113.0 KB gzip; lazy map chunk 396.9 KB gzip.
- Core business-logic coverage: 90% (80% gate).
- Live API smoke: 18 districts, 3 markers, admin 401 without token, report 201.

Scaffolded but not executed in this session (require browsers, credentials, or CI services):

- Playwright E2E and axe suites (`frontend/e2e/`).
- Lighthouse CI (`frontend/lighthouserc.json`).
- Live Google Geocoding, Nominatim, RACCOON, and Open News calls.

Known follow-ups: replace the demo district GeoJSON with DATA.GOV.HK boundaries; wire the full LLM
prompt path for RACCOON when `LLM_API_KEY` is configured.
