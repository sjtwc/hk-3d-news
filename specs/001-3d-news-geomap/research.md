# Phase 0 Research — 3D News Geo-Map

**Feature**: `001-3d-news-geomap` | **Date**: 2026-12-03

This document resolves every unknown in the plan's Technical Context. Each decision follows the
required format: decision, rationale, alternatives considered.

## R1. News acquisition: Open News API first, Playwright fallback

**Decision**: Use the `open-news-api` Python package (Open News, MIT license) as the primary
acquisition client, wrapped behind a `NewsSourceAdapter` interface. Use RSS/structured discovery
where available. Use Playwright (via `open-news-api[js]` or a dedicated adapter) only when a
configured source exposes neither a feed nor an API and requires JavaScript rendering.

**Rationale**: Open News is a maintained Python toolkit that provides `fetch()`, `search()`,
`get_article()`, and `discover_and_get()` with RSS-first discovery, article extraction, deduplication
of exact normalized URLs, and optional Playwright rendering. It matches the spec's "RSS/API first,
web fallback" rule and avoids building a crawler from scratch. Wrapping it behind our own adapter
keeps the vendor replaceable and testable with recorded fixtures.

**Alternatives considered**:

- Scrapy: powerful but heavier, and we would still need extraction, discovery, and rendering logic.
- Newspaper3k / trafilatura only: useful extractors but no provider fallback or discovery.
- Direct `feedparser` + `httpx` + Playwright: viable, but duplicates Open News's maintained
  acquisition and extraction paths; kept as the adapter's internal fallback if Open News regresses.

**Notes**: The `location` hint in Open News is a hint, not a guarantee of publisher geography, so we
enforce a per-source domain allowlist (R2). `open-news-api` requires Python 3.10+; we target 3.12.

## R2. Source curation and Hong Kong relevance

**Decision**: Sources are a curated allowlist of Hong Kong outlets configured by an administrator.
Each source records its publisher domains and preferred acquisition mode (`open_news`, `rss`, `api`,
`web`). Collection is restricted to the source's domains. A story is retained only if it references
at least one Hong Kong district or place (FR-005); a source's `location` hint never overrides that
check.

**Rationale**: "Any publisher, curated" plus an explicit relevance check satisfies the clarified
scope while preventing open-web drift. Domain allowlisting also reduces scraping risk and makes
fixtures deterministic.

**Alternatives considered**:

- Broad web discovery: rejected as unbounded scope, higher legal/operational risk, and poor test
  determinism.
- Trust the API's location filter: rejected because Open News documents `location` as a hint.

## R3. Bilingual NER with spaCy, OpenCC, and a district gazetteer

**Decision**: Run two spaCy pipelines: `en_core_web_trf` for English and `zh_core_web_trf` for
Chinese. For Traditional Chinese, convert text to Simplified with OpenCC (`t2s`) before the Chinese
pipeline, then map entity spans back to the original text with an explicit character-offset
alignment table. Add a spaCy `EntityRuler`/phrase matcher seeded from Hong Kong district names,
aliases, and landmark names in both English and Traditional Chinese.

**Rationale**: spaCy's Chinese pipelines exist (`zh_core_web_sm/md/lg/trf`) and recognize `GPE`,
`LOC`, and `FAC`, but their training data and tokenization are oriented to Simplified Chinese. The
spaCy maintainers note that a Traditional-Chinese-compatible dictionary/model is needed for
Traditional input. OpenCC plus offset alignment keeps the requested spaCy stack while handling
Traditional text; the gazetteer closes recall gaps for dense local names. The extractor is a
deterministic, unit-testable component with recorded Chinese and English fixtures.

**Alternatives considered**:

- English-only spaCy: rejected by the clarified language scope.
- Swap in HanLP/Stanza for Chinese: better Chinese support but violates the spaCy choice and adds a
  second NLP stack; revisit if accuracy falls below the SC-012 threshold.
- LLM-only extraction: rejected for cost, latency, and non-determinism on the hot ingestion path;
  the LLM is used only for low-confidence disambiguation (R4).

**Validation**: Labeled EN and zh-Hant samples assert ≥85% district-assignment accuracy per language
(SC-012) and <5% homograph false positives (SC-002).

## R4. Tiered geocoding and district resolution

**Decision**: Resolve mentions in four stages:

1. **Gazetteer exact/alias match** against the local Hong Kong district and landmark gazetteer.
2. **Google Geocoding API** as the primary geocoder, constrained with `region=hk`, Hong Kong bounds,
   and `components=country:HK`; accept only results inside Hong Kong.
3. **Nominatim** as the fallback when Google returns no acceptable result or is unavailable.
4. **RACCOON-style RAG disambiguation** for low-confidence or ambiguous mentions: retrieve candidate
   Hong Kong places from a GeoNames-derived index, supply the article context, and ask an LLM to pick
   the coordinate/place. Accept only candidates inside Hong Kong and above a confidence threshold.

After a coordinate is obtained, assign the district with a PostGIS point-in-polygon join against
authoritative district boundaries (R5). If the point falls just outside the polygon (for example,
harbour water), use the nearest district within a bounded tolerance; otherwise fail and retry
(FR-023). Never plot a guessed district (SC-006).

**Rationale**: This uses each tool for its strength: the gazetteer is cheap and exact; Google has the
best coverage; Nominatim provides an OSM fallback under a clear usage policy; RACCOON adds article
context for names that are genuinely ambiguous. Restricting every accepted result to Hong Kong
enforces FR-011. The final district comes from our own polygons, not a vendor label, which keeps the
persistent data independent of Google's caching terms (R6).

**Alternatives considered**:

- Google only: no article context, weaker on ambiguous local names, single point of failure.
- Nominatim only: public instance is rate-limited to 1 req/s and has uneven Hong Kong landmark
  coverage.
- RACCOON for every mention: RACCOON requires an LLM call and a GeoNames/Elasticsearch index; its
  paper reports population bias and recall limits. It is too slow/costly as the default and is
  reserved for low-confidence cases.
- LLM-only geocoding: non-deterministic, costly, and hard to audit at scale.

**RACCOON integration note**: RACCOON is research reference code
(`github.com/jonlin223/RACCOON-geocoding`, arXiv:2501.11440), implemented with LangChain, Elasticsearch,
GeoNames, and an LLM (GPT-4o-mini/Gemini in the paper). We adapt the approach (candidate retrieval +
context prompt + constrained output) rather than importing the scripts unchanged, add a timeout and
per-run cost cap, and keep a deterministic fallback. The adaptation and its license/attribution are
recorded in the repository.

## R5. Authoritative Hong Kong district boundaries

**Decision**: Seed the 18 official district boundaries from Hong Kong open data (DATA.GOV.HK district
boundary dataset / the ArcGIS Hong Kong District Boundary layer) into PostGIS as
`geometry(MultiPolygon, 4326)`. Use these polygons for point-in-polygon assignment, map overlays, and
district centroids. Store canonical English and Traditional Chinese names plus aliases in the same
table.

**Rationale**: The map's unit is the 18 districts (clarified). An authoritative local boundary set is
more stable than vendor geocoder labels, supports spatial indexing, and gives the frontend district
geometry for highlighting and accessible list grouping.

**Alternatives considered**:

- Derive districts from Google results: vendor-dependent and subject to caching terms.
- Hand-drawn bounding boxes: inaccurate at boundaries and around islands.
- Use neighborhood-level OSM polygons: out of scope for v1 (18 districts only).

## R6. Geocoding terms, caching, and rate limits

**Decision**:

- **Google**: cache latitude/longitude for at most 30 consecutive days, per the Google Maps Platform
  Service Specific Terms for the Geocoding API. Persist the derived district ID and our own boundary
  geometry indefinitely; do not persist Google coordinates beyond the cache window.
- **Nominatim**: use a self-hosted instance or a single public client limited to ≤1 request/second
  with an identifying `User-Agent`; cache responses; never bulk-download. Self-hosting is an optional
  Compose profile.
- **RACCOON/LLM**: cap calls per ingestion run, log token usage, and degrade to the deterministic
  tiers on timeout or budget exhaustion.

**Rationale**: These are the actual operational constraints of the chosen providers. Designing the
persistent model around our own district geometry keeps the product compliant while still caching for
performance. The public Nominatim policy explicitly requires ≤1 req/s, caching, and a real User-Agent.

**Alternatives considered**:

- Persist Google coordinates indefinitely: conflicts with the 30-day cache term.
- Rely on public Nominatim at article volume: would exceed 1 req/s and risk IP blocks.
- No cache: unnecessary cost and latency for repeated place names.

## R7. Queue and scheduling: Redis + Celery (not pg-boss)

**Decision**: Use Redis 7 as the Celery broker/result backend, with Celery workers for ingestion,
NLP, geocoding, and marker refresh, and Celery Beat for per-source schedules. Use Redis counters for
rate limiting.

**Rationale**: `pg-boss` is a Node.js job queue; it is not a Python library and would force a second
runtime or an incompatible bridge. Celery is the established Python queue with scheduling, retries,
rate limits, and visibility, and Redis is explicitly one of the user's two acceptable options.

**Alternatives considered**:

- pg-boss: rejected as Node-only.
- ARQ/RQ: simpler Redis queues, but weaker scheduling/retry ecosystem and fewer operational
  references for mixed periodic + ad-hoc ingestion.
- PostgreSQL-backed queue (PGQueuer): reduces infrastructure but loses the user's stated Redis option
  and adds database contention on the same PostGIS instance.

## R8. Backend framework and data access

**Decision**: FastAPI + Pydantic v2 for the HTTP API, SQLAlchemy 2.0 async with `asyncpg`, Alembic for
migrations, and repository/service modules around the ORM. Use lifespan-managed engine/session
factories, one session per request, and `expire_on_commit=False`.

**Rationale**: FastAPI gives typed request/response models, automatic OpenAPI (which feeds the
contract tests), async I/O for geocoding and ingestion APIs, and strong ecosystem support. SQLAlchemy
2.0 async is the standard pairing and keeps complex PostGIS queries explicit.

**Alternatives considered**:

- Django REST Framework: mature but heavier; async support is less natural for the geocoding and
  ingestion I/O.
- Flask: minimal but requires assembling validation, OpenAPI, and async support.
- Raw asyncpg: fastest but loses migration/ORM ergonomics for a multi-entity model.

## R9. Frontend and 3D rendering

**Decision**: React 19 + TypeScript + Vite 7. Render the map with MapLibre GL JS 6 and add Three.js
markers through `maplibre-gl-three`'s `ThreeDManager`/custom layer (the approach in MapLibre's
official "Add 3D Tiles, 3D objects and models using Three.js" example). Use one `InstancedMesh` of
extruded hexagonal prisms for the 18 district markers, with raycasting for selection. Load the map
engine as a lazy route chunk.

**Rationale**: MapLibre documents a supported Three.js bridge that handles the WebGL context,
projection matrix, terrain, and globe/mercator transition. `InstancedMesh` keeps the draw call count
low even if markers grow. Lazy loading isolates the library weight from the critical path (the
recorded JS budget exception). React + Vite + TanStack Query give a typed, testable UI with a mature
data-fetching layer.

**Alternatives considered**:

- MapLibre `fill-extrusion` only: simpler and smaller, but does not satisfy the explicit Three.js
  requirement or allow custom marker geometry/animation.
- `threebox`: Mapbox-oriented and not maintained for MapLibre v6.
- Raw custom layer without `maplibre-gl-three`: works but reimplements projection/terrain glue.
- Svelte/Vue: viable, but the team's component-library and testing choices are not constrained by the
  spec; React has the broadest ecosystem for the required accessibility and admin surfaces.

**Note**: Pin `maplibre-gl` and `maplibre-gl-three` versions together and cover the render path with a
Playwright visual smoke test; the bridge is relatively new.

## R10. Client state, filters, and URLs

**Decision**: Keep filter state in the URL query string (time range, sources, topics, district) and
mirror it with TanStack Query keys. Use `GET /api/v1/markers` with the same filter parameters. The
accessible list view reads the same query.

**Rationale**: Shareable, bookmarkable filter states; a single source of truth for map and list; easy
to test with Playwright. Avoids a client-state library for server state.

**Alternatives considered**:

- Local component state: loses shareability and complicates the list/map sync.
- Redux/Zustand for server data: duplicates TanStack Query and adds boilerplate.

## R11. Deduplication

**Decision**: Normalize canonical URLs (strip tracking parameters, resolve redirects), hash the
normalized URL, and additionally compute a content SimHash over the headline + lead paragraph. Treat
articles as duplicates when the URL hash matches, or when SimHash distance is below a tuned threshold
and the titles are similar. Keep the earliest observed source as the primary and record alternates.

**Rationale**: Hong Kong outlets syndicate heavily; URL-only dedup misses cross-publisher copies, and
title-only dedup over-merges. The two-signal approach is deterministic and testable with fixtures.

**Alternatives considered**:

- URL-only: misses syndication.
- LLM similarity: costly and non-deterministic on the ingestion path.
- Open News's exact-URL merge only: useful but insufficient across publishers.

## R12. Admin authentication

**Decision**: Protect admin routes with a bearer token supplied via environment/secret manager
(`ADMIN_API_TOKEN`), compared in constant time. Rate-limit admin and report endpoints. Public map
routes remain anonymous. Keep the auth dependency isolated so an OIDC provider can replace it later.

**Rationale**: The spec requires restricted source management but does not define identity
providers. A single operator token is the smallest compliant control for v1 and avoids building an
account system that is explicitly out of scope.

**Alternatives considered**:

- Full user accounts/OIDC: out of scope and unnecessary for one operator.
- Network allowlist only: brittle and insufficient as the sole control.
- No auth: violates the security constraint and FR-001/FR-020 intent.

## R13. Observability

**Decision**: structlog JSON logs with request IDs; Prometheus metrics for request latency, ingestion
counts, source failures, geocoder latency/errors, and RACCOON cost; `/health/live` and `/health/ready`
endpoints; persisted ingestion runs for operator history. Alert when a source fails twice consecutively
or freshness exceeds 2× its interval.

**Rationale**: Matches the constitution's observability constraint and makes SC-004/SC-009
diagnosable. Ingestion runs also give the admin UI its data without a separate metrics store.

**Alternatives considered**:

- Logs only: insufficient for freshness/SLO alerting.
- Full OpenTelemetry stack: valuable later; Prometheus + structured logs is proportionate for v1.

## R14. Testing strategy

**Decision**: TDD at three levels:

- **Unit**: extraction, relevance, dedup, tiered resolver, confidence rules, marker aggregation.
- **Integration**: FastAPI routes against a PostGIS testcontainer; adapters against recorded fixtures
  with respx; Celery tasks invoked eagerly.
- **E2E**: Playwright against a seeded stack — open map, select district, filter, search in EN and
  zh-Hant, open list view by keyboard, admin add source, report a district.
- **Contract**: schemathesis validates the running API against `contracts/openapi.yaml`; the frontend
  API client is generated or type-checked against the same schema.

**Rationale**: Aligns with the non-negotiable testing principle and the 80% core-logic coverage floor;
deterministic fixtures avoid live third-party calls.

**Alternatives considered**:

- Live API tests: flaky, costly, and prohibited by the constitution's determinism rule.
- Snapshot-only frontend tests: misses interaction and accessibility regressions.

## R15. Local and production runtime

**Decision**: Docker Compose for local development: `postgres` (PostGIS image), `redis`, `api`,
`worker`, `beat`, `web`, and an optional `nominatim` profile. Production uses the same images on a
container host behind Nginx. CI runs lint/type/unit/integration/contract/build, then Playwright E2E
against the Compose stack.

**Rationale**: Reproducible environments, one-command onboarding, and parity between local and
production. The optional Nominatim profile keeps the default dev loop light while allowing a
policy-compliant fallback at volume.

**Alternatives considered**:

- Kubernetes: overkill for the expected scale.
- Serverless: poor fit for Celery workers and long-running ingestion.
- SQLite: lacks PostGIS.

## Resolved Unknowns Summary

| Unknown | Resolution |
|---------|------------|
| What "open-news-api" refers to | `open-news-api` PyPI package (Open News, MIT), wrapped behind an adapter |
| RACCOON's role | Low-confidence RAG disambiguation tier, adapted with cost caps |
| Traditional Chinese spaCy support | OpenCC `t2s` + `zh_core_web_trf` + span alignment + gazetteer |
| MapLibre + Three.js integration | `maplibre-gl-three` `ThreeDManager` per MapLibre's official example |
| Redis vs pg-boss | Redis + Celery; pg-boss is Node-only |
| Google geocoding caching | ≤30-day coordinate cache; persist only derived district IDs + open-data geometry |
| Nominatim usage | ≤1 req/s, identifying User-Agent, cache, optional self-host |
| District geometry source | DATA.GOV.HK / ArcGIS Hong Kong District Boundary, seeded to PostGIS |
| Admin auth | Bearer token from env, isolated auth dependency |

## References

- Open News (`open-news-api`): <https://github.com/alphap365/open-news> and
  <https://pypi.org/project/open-news-api/>
- RACCOON paper: <https://arxiv.org/abs/2501.11440>; reference code:
  <https://github.com/jonlin223/RACCOON-geocoding>
- spaCy Chinese pipelines: <https://spacy.io/models/zh>
- MapLibre Three.js example:
  <https://maplibre.org/maplibre-gl-js/docs/examples/add-3d-tiles-3d-objects-and-models-using-threejs/>
- Google Geocoding caching policy:
  <https://developers.google.com/maps/documentation/geocoding/policies> and
  <https://cloud.google.com/maps-platform/terms/maps-service-terms>
- Nominatim usage policy: <https://operations.osmfoundation.org/policies/nominatim/>
- Hong Kong district boundary data: <https://data.gov.hk/en-data/dataset/hk-had-json1-historical-district-boundary>
  and <https://hub.arcgis.com/datasets/2d44b0c99a9a45bd96858ee961b87bf4_0>
- FastAPI + SQLAlchemy 2.0 async guidance:
  <https://fastapi.tiangolo.com/tutorial/sql-databases/>
