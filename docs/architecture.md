# Architecture

## Runtime Components

```text
Browser (React + MapLibre + Three.js)
        │  REST /api/v1
        ▼
FastAPI ── PostgreSQL 16 + PostGIS (districts, articles, mentions, runs)
   │
   ├── Redis 7 ── Celery workers (ingestion, NLP, geocoding)
   └── Celery Beat (per-source schedule, retention, marker refresh)
```

## Ingestion Flow

1. **Acquire** — `NewsSourceAdapter` chooses RSS/API/Open News before the Playwright web fallback.
2. **Normalize/dedup** — canonical URL hashing and SimHash near-duplicate detection.
3. **Relevance** — retain a story only when it references Hong Kong or an HK district/place.
4. **Extract** — spaCy EN/zh-Hant plus a gazetteer/EntityRuler; OpenCC aligns Traditional Chinese
   spans back to the original text.
5. **Resolve** — gazetteer → Google → Nominatim → RACCOON-style RAG; every accepted coordinate must
   fall inside Hong Kong.
6. **Assign** — PostGIS point-in-polygon against the 18 district boundaries, with a bounded
   nearest-district tolerance for harbour/edge points.
7. **Aggregate** — one resolved district per article; the marker service computes counts, recency,
   dominant topic, and a log-scale height weight.

## Key Design Decisions

- **District as the unit.** The map has exactly 18 markers; aggregation is a database query, not a
  client-side clustering problem.
- **Local geometry over vendor labels.** The final district is derived from our own polygons, so the
  persistent model is independent of Google's caching terms.
- **Tiered geocoding.** Cheap exact matching first; context-aware disambiguation only for
  low-confidence mentions, with a per-run cost cap.
- **Lazy 3D engine.** MapLibre + Three.js are loaded only on the map route, keeping the critical path
  within the 200 KB budget.
- **Accessible alternative.** `/list` exposes every map task without the WebGL canvas.

## Data Model

See [data-model.md](../specs/001-3d-news-geomap/data-model.md) for tables, constraints, indexes, and
state transitions. The API contract is
[openapi.yaml](../specs/001-3d-news-geomap/contracts/openapi.yaml).

## Frontend Structure

- `src/app` — shell, routes, providers, admin gate
- `src/components/map` — MapLibre map, Three.js marker layer, legend, marker styling
- `src/components/filters` — time/source/topic filters, district search, empty state
- `src/components/district-detail` — marker detail, article list, report dialog
- `src/features` — map page, accessible list page, admin page
- `src/lib` — API client, query hooks, i18n
- `src/styles` — design tokens and global styles

## Security Boundaries

- Public routes are anonymous and rate-limited where user-triggered.
- Admin routes require `ADMIN_API_TOKEN` as a bearer token.
- API keys (Google, LLM) live only on the server.
- Logs scrub secret-shaped values; no PII is collected.
