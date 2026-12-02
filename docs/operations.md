# Operations

## Environment

Copy `.env.example` to `.env`. Required for ingestion: `DATABASE_URL`, `REDIS_URL`,
`GOOGLE_MAPS_API_KEY`, `ADMIN_API_TOKEN`. Optional: `LLM_API_KEY` for RACCOON disambiguation,
`NOMINATIM_BASE_URL`, `NOMINATIM_USER_AGENT`.

## Local Stack

```bash
docker compose -f infra/docker-compose.yml up -d postgres redis
cd backend && uv sync --extra dev && uv run alembic upgrade head
uv run python scripts/seed_districts.py
uv run python scripts/seed_demo_data.py
uv run uvicorn geo_news.api.main:app --reload --port 8000
```

Workers and beat:

```bash
uv run celery -A geo_news.tasks.celery_app worker -l info
uv run celery -A geo_news.tasks.celery_app beat -l info
```

## Migrations

`alembic upgrade head` creates the extensions, tables, indexes, and the `district_markers`
materialized view. The development app can also bootstrap schema with `AUTO_CREATE_SCHEMA=true`.

## Adding a Source

Use the admin UI at `/admin` or `POST /api/v1/sources` with the bearer token. Validate:

- at least one domain
- `acquisition=rss` requires `feed_url`
- `acquisition=api` requires `api_provider`
- refresh interval between 5 and 1440 minutes

## Failure Handling

- A source is marked failing after two consecutive failures; other sources continue.
- Failed geocoding is retried up to three times and never plots a guessed district.
- Ingestion runs persist counts and errors for the admin status view.

## Retention

The daily retention job deletes articles past `retention_expires_at` (90 days by default) and their
mentions, and evicts expired geocode-cache rows. Google coordinates are cached for at most 30 days.

## Production Notes

- Run the API behind TLS; set `ENVIRONMENT=production` and a strong `ADMIN_API_TOKEN`.
- Use a container host with the Compose images or translate them to your orchestrator.
- Prefer the self-hosted Nominatim profile at volume; keep the public instance under 1 req/s.
- Replace the demo district GeoJSON with authoritative DATA.GOV.HK boundaries.
