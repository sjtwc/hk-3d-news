# Implementation Plan: 3D News Geo-Map

**Branch**: `001-3d-news-geomap` | **Date**: 2026-12-03 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-3d-news-geomap/spec.md`

## Summary

Build a Hong Kong-focused 3D news map. A Python ingestion pipeline collects articles from a curated
list of Hong Kong outlets, preferring Open News API and RSS/structured interfaces and falling back to
Playwright for pages that require rendering. spaCy extracts place mentions in Traditional Chinese and
English; a tiered resolver maps them to one of Hong Kong's 18 districts using Google Geocoding API,
Nominatim, an adapted RACCOON RAG disambiguation step, and authoritative district boundaries in
PostGIS. A React/TypeScript frontend renders the 18 district markers as Three.js extrusions on a
MapLibre GL JS map, with filters, bilingual search, an accessible list view, and an admin surface for
source management and ingestion health.

## Technical Context

**Language/Version**: Python 3.12 (backend, workers); TypeScript 5.9 on Node.js 22 (frontend, tooling)

**Primary Dependencies**:

- Backend: FastAPI, Pydantic v2, SQLAlchemy 2.0 (async, asyncpg), Alembic, Celery 5, redis-py,
  `open-news-api`, Playwright, spaCy 3.8 (`en_core_web_trf`, `zh_core_web_trf`), OpenCC, Google
  Geocoding API client, Nominatim client, adapted RACCOON (LangChain + GeoNames + LLM), structlog,
  Prometheus instrumentation.
- Frontend: React 19, Vite 7, TypeScript, MapLibre GL JS 6, Three.js r186 via `maplibre-gl-three`,
  TanStack Query, React Router, Radix UI primitives, CSS design tokens, i18next.
- Infrastructure: PostgreSQL 16 + PostGIS 3.4, Redis 7, Docker Compose, Nginx, GitHub Actions.

**Storage**: PostgreSQL 16 + PostGIS (districts, articles, mentions, sources, ingestion runs,
geocode cache); Redis 7 (Celery broker/result backend, rate-limit counters). No object storage in v1;
article text is stored in PostgreSQL.

**Testing**: pytest + pytest-asyncio + httpx (API), testcontainers with the PostGIS image
(integration), respx (HTTP mocks), schemathesis (OpenAPI contract), Vitest + Testing Library
(frontend unit), Playwright (E2E and accessibility), Ruff + mypy + ESLint + `tsc --noEmit` (quality
gates).

**Target Platform**: Linux containers (Docker Compose locally, container host in production);
modern evergreen browsers with WebGL2 (Chrome, Edge, Firefox, Safari last two versions).

**Project Type**: Web application — Python API + Celery workers + React SPA + infrastructure.

**Performance Goals**:

- API read endpoints p95 ≤ 300 ms; write/admin endpoints p95 ≤ 500 ms.
- Map LCP ≤ 2.5 s and INP ≤ 200 ms at p75 on mid-range mobile/broadband.
- Critical-path JavaScript ≤ 200 KB gzipped; the lazy-loaded map chunk target ≤ 600 KB gzipped
  (recorded budget exception for MapLibre + Three.js).
- Sustain ≥ 30 fps while rotating/zooming with all 18 districts and 1,000 loaded articles.
- 95% of healthy sources reflected on the map within 2× their refresh interval.

**Constraints**:

- Hong Kong only: curated sources, HK districts only, no open-web crawling.
- RSS/API acquisition first; Playwright is a fallback for sources that offer neither.
- Google Geocoding results may be cached for at most 30 consecutive days; persistent storage uses
  HK open-data district geometry and derived district IDs, not Google coordinates.
- Public Nominatim is limited to 1 request/second with an identifying User-Agent; prefer a
  self-hosted Nominatim profile if volume grows.
- WCAG 2.2 AA, including a keyboard-accessible non-visual list alternative.
- Secrets (Google key, LLM key, admin token) come from environment variables or a secrets manager.
- Admin surface is protected in v1 by a bearer token; public viewing is anonymous.

**Scale/Scope**: 18 districts, 20–50 curated sources, 1,000–5,000 articles/day, 90-day retention
(≈450k articles ceiling), ~1,000 concurrent map viewers, 2 supported languages.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle / Gate | Status | Evidence |
|------------------|--------|----------|
| I. Code Quality | PASS | Ruff + mypy strict (Python), ESLint + Prettier + `tsc --noEmit` (TS), pre-commit hooks, typed API schemas, env-based secrets. |
| II. Testing (NON-NEGOTIABLE) | PASS | TDD workflow; unit/integration/E2E tiers; ≥80% coverage on domain logic; OpenAPI contract tests; deterministic fixtures with respx/testcontainers; Playwright E2E. |
| III. UX Consistency | PASS | Single token source (`frontend/src/styles/tokens.css`), shared component library, explicit loading/empty/error states, bilingual copy, WCAG 2.2 AA and list view. |
| IV. Performance | PASS (recorded exception) | API and Core Web Vitals budgets enforced in CI. Critical-path JS ≤200 KB; the map engine chunk is lazy-loaded and its larger budget is recorded in Complexity Tracking. |
| Security & privacy | PASS | Server-side validation, bearer-protected admin routes, secrets externalized, no PII, structured logs scrub secrets. |
| Dependencies | PASS | All chosen libraries are maintained and license-compatible (MIT/BSD/Apache-2.0); RACCOON adapted under its license with attribution. |
| Observability | PASS | Structured JSON logs, request metrics, ingestion-run records, health endpoints, alerting on source failures. |
| Accessibility & i18n | PASS | Externalized EN/zh-Hant copy, keyboard navigation, list alternative, text-expansion-tolerant layout. |
| Development workflow | PASS | Spec → plan → tasks → implement; CI gates lint/type/test/build; review required. |

No unresolved clarifications remain. The only budget deviation is the lazy-loaded 3D map chunk, which
is justified and tracked below.

## Project Structure

### Documentation (this feature)

```text
specs/001-3d-news-geomap/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   ├── openapi.yaml     # Public + admin REST contract
│   └── ui-contract.md   # Map interaction, marker encoding, accessibility contract
└── tasks.md             # Phase 2 output (/speckit.tasks — not created here)
```

### Source Code (repository root)

```text
backend/
├── pyproject.toml
├── alembic/
│   ├── env.py
│   └── versions/
├── data/
│   └── hk_districts.geojson       # Authoritative 18-district boundaries (seeded)
├── scripts/
│   ├── seed_districts.py
│   └── seed_demo_data.py
├── src/geo_news/
│   ├── api/
│   │   ├── main.py
│   │   ├── deps.py
│   │   └── routes/
│   │       ├── health.py
│   │       ├── districts.py
│   │       ├── markers.py
│   │       ├── articles.py
│   │       ├── sources.py
│   │       ├── ingestion.py
│   │       └── reports.py
│   ├── core/
│   │   ├── config.py
│   │   ├── logging.py
│   │   ├── security.py
│   │   └── metrics.py
│   ├── db/
│   │   ├── session.py
│   │   ├── base.py
│   │   ├── models/
│   │   └── repositories/
│   ├── domain/
│   │   ├── enums.py
│   │   └── schemas/
│   ├── ingestion/
│   │   ├── adapters/
│   │   │   ├── base.py
│   │   │   ├── open_news.py
│   │   │   ├── rss.py
│   │   │   └── playwright.py
│   │   ├── pipeline.py
│   │   ├── relevance.py
│   │   └── dedup.py
│   ├── nlp/
│   │   ├── pipelines.py           # spaCy EN + zh-Hant (OpenCC + offset alignment)
│   │   ├── gazetteer.py           # district/landmark aliases
│   │   └── extractor.py
│   ├── geocoding/
│   │   ├── google.py
│   │   ├── nominatim.py
│   │   ├── raccoon.py             # adapted RAG disambiguation
│   │   ├── resolver.py            # tiered resolution + confidence
│   │   ├── cache.py
│   │   └── spatial.py             # point-in-polygon district assignment
│   ├── services/
│   │   ├── markers.py
│   │   ├── articles.py
│   │   ├── sources.py
│   │   └── reports.py
│   └── tasks/
│       ├── celery_app.py
│       └── jobs.py
└── tests/
    ├── unit/
    ├── integration/
    ├── contract/
    └── e2e/

frontend/
├── package.json
├── vite.config.ts
├── src/
│   ├── app/
│   │   ├── App.tsx
│   │   ├── router.tsx
│   │   └── providers.tsx
│   ├── components/
│   │   ├── ui/                    # shared component library
│   │   ├── map/
│   │   │   ├── NewsMap.tsx
│   │   │   ├── DistrictMarkerLayer.tsx
│   │   │   └── useThreeMarkers.ts
│   │   ├── filters/
│   │   └── district-detail/
│   ├── features/
│   │   ├── map/
│   │   ├── district-list/         # accessible non-visual alternative
│   │   └── sources-admin/
│   ├── lib/
│   │   ├── api/
│   │   ├── query/
│   │   └── i18n/
│   ├── styles/
│   │   ├── tokens.css
│   │   └── global.css
│   └── test/
├── e2e/
└── public/

infra/
├── docker-compose.yml
├── Dockerfile.api
├── Dockerfile.web
├── nginx.conf
└── nominatim/
    └── README.md                  # optional self-hosted profile
```

**Structure Decision**: Web application with `backend/` (FastAPI + Celery) and `frontend/` (React SPA),
plus `infra/` for local orchestration. The backend is split by responsibility so ingestion, NLP,
geocoding, and serving can be tested and scaled independently.

## Phase 0 — Research

All unknowns are resolved in [research.md](./research.md), including `open-news-api` capabilities,
RACCOON's role and limits, Traditional Chinese spaCy handling, the MapLibre + Three.js integration,
the Redis vs pg-boss decision, and Google/Nominatim caching rules.

## Phase 1 — Design & Contracts

- [data-model.md](./data-model.md) — entities, SQL types, constraints, indexes, state transitions.
- [contracts/openapi.yaml](./contracts/openapi.yaml) — REST API contract (OpenAPI 3.1).
- [contracts/ui-contract.md](./contracts/ui-contract.md) — marker encoding, filter/search, states,
  bilingual and accessibility contract.
- [quickstart.md](./quickstart.md) — runnable end-to-end validation scenarios.

## Post-Design Constitution Re-Check

| Gate | Status | Notes |
|------|--------|-------|
| Code Quality | PASS | Typed schemas and module boundaries hold across API, pipeline, and frontend. |
| Testing | PASS | Contract file enables schemathesis; deterministic adapters mocked with respx; PostGIS via testcontainers. |
| UX Consistency | PASS | UI contract fixes token usage, states, bilingual naming, and list-view behavior. |
| Performance | PASS (exception recorded) | Critical path stays ≤200 KB; 3D engine is a lazy chunk with a recorded 600 KB target. |
| Security | PASS | Admin routes require bearer auth; geocoding keys server-side only; no PII stored. |
| Observability | PASS | Ingestion-run persistence plus metrics/logs cover the critical path. |

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Lazy 3D map chunk exceeds the 200 KB initial-JS budget (target ≤600 KB gzipped) | The feature requires MapLibre GL JS + Three.js for a 3D map; both libraries are inherently large. | A 2D `fill-extrusion`-only map or static image would violate the "3D map" requirement and the Three.js choice; lazy-loading keeps the critical path within budget while isolating the cost to users who open the map. |
| Third-party LLM dependency for RACCOON disambiguation | Ambiguous district names need article-level context; RACCOON's RAG approach outperforms gazetteer-only resolution. | Using Google/Nominatim alone mis-resolves ambiguous names and has no article context; RACCOON is restricted to low-confidence mentions with per-run cost caps and a deterministic fallback. |
