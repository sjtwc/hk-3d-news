# Observability

## Signals

- **Structured logs** (structlog JSON): request IDs, ingestion outcomes, source failures, geocoder
  errors. Secret-shaped values are scrubbed.
- **Metrics** (Prometheus): request latency/status, ingestion counts, source failures, geocoder calls,
  RACCOON usage.
- **Ingestion runs** (PostgreSQL): durable per-source history with counts and errors for the admin UI.
- **Health**: `/api/v1/health/live` and `/api/v1/health/ready` (database + Redis).

## Alerts

See [infra/prometheus/alerts.yml](../infra/prometheus/alerts.yml):

- `SourceFailing` — two failures in ten minutes.
- `IngestionStale` — no successful ingestion for two hours.
- `ApiLatencyHigh` — API read p95 above 300 ms.

## SLOs

- API read p95 ≤300 ms; write/admin p95 ≤500 ms.
- Map LCP ≤2.5 s; INP ≤200 ms at p75.
- 95% of healthy sources reflected within 2× their refresh interval.
- Critical-path JS ≤200 KB gzip; lazy map chunk ≤600 KB gzip (approved exception).

## Runbook Pointers

- Blank map → check WebGL2, style URL, and browser console.
- No markers → inspect ingestion run errors, source domains, `hk_relevant` rows, and credentials.
- Chinese extraction gaps → confirm the zh model/OpenCC install and gazetteer aliases.
- Geocoder 403/429 → verify User-Agent and 1 req/s limit; prefer self-hosted Nominatim.
