# Performance Report

**Date**: 2026-12-03 | **Feature**: `001-3d-news-geomap`

## Bundle Budget (constitution IV)

The first build shipped a single 529 KB gzip entry bundle. That violated the 200 KB critical-path
budget, so the map route and admin/list routes were lazy-loaded and MapLibre/Three were split into
vendor chunks.

| Chunk | Gzip |
|-------|------|
| Entry (`index-*`) | 113.0 KB |
| `maplibre-*` | 285.6 KB |
| `three-*` | 117.0 KB |
| `MapPage-*` | 3.8 KB |
| `AdminPage-*` | 3.0 KB |
| `DistrictListPage-*` | 1.3 KB |
| CSS (entry) | 1.9 KB |
| CSS (maplibre) | 10.1 KB |

- Critical-path JS: **113.0 KB gzip** → within the 200 KB budget.
- Lazy map chunk: **≈397 KB gzip** (maplibre + three + MapPage) → within the approved 600 KB
  exception recorded in `plan.md` Complexity Tracking.

## Runtime Targets

| Metric | Target | Status |
|--------|--------|--------|
| Map LCP | ≤2.5 s p75 | Not yet measured with Lighthouse CI |
| INP | ≤200 ms p75 | Not yet measured |
| Rotate/zoom | ≥30 fps with 18 markers + 1,000 articles | Not yet measured on device |
| API read p95 | ≤300 ms | Perf test scaffolded; not run against production-like data |
| API write p95 | ≤500 ms | Perf test scaffolded |
| Source freshness | 95% within 2× refresh interval | Ingestion runs persist the data; alert defined |

## Notes

- The map uses one `InstancedMesh`-style set of meshes (one per district) and a single Three.js scene.
- Filter changes reuse the map and WebGL context; they do not recreate the map.
- A low-power fallback is documented in the UI contract (reduce terrain detail / disable idle motion).

## Follow-up

Run `npx lighthouse` against `/` and `/list` on a mid-range mobile profile, and capture the
`quickstart.md` performance checks in CI before the first production release.
