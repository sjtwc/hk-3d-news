# Dependencies and Licenses

## Backend

| Package | Purpose | License |
|---------|---------|---------|
| FastAPI | HTTP API | MIT |
| SQLAlchemy | ORM / async access | MIT |
| asyncpg | PostgreSQL driver | Apache-2.0 |
| GeoAlchemy2 | PostGIS types | BSD-3-Clause |
| Alembic | Migrations | MIT |
| Celery | Task queue | BSD-3-Clause |
| redis-py | Redis client | MIT |
| httpx | HTTP client | BSD-3-Clause |
| feedparser | RSS/Atom parsing | BSD-2-Clause |
| BeautifulSoup4 | HTML extraction | MIT |
| structlog | Structured logs | Apache-2.0 / MIT |
| Prometheus FastAPI Instrumentator | Metrics | ISC |
| spaCy | NLP (optional extra) | MIT |
| OpenCC Python | zh-Hant conversion (optional extra) | Apache-2.0 |
| open-news-api | Acquisition (optional extra) | MIT |
| Playwright | Web fallback (optional extra) | Apache-2.0 |

## Frontend

| Package | Purpose | License |
|---------|---------|---------|
| React | UI | MIT |
| React Router | Routing | MIT |
| TanStack Query | Server state | MIT |
| MapLibre GL JS | Map rendering | BSD-3-Clause |
| Three.js | 3D markers | MIT |
| i18next / react-i18next | Bilingual UI | MIT |
| Vite | Build tool | MIT |
| Vitest / Testing Library | Tests | MIT |
| Playwright | E2E | Apache-2.0 |

## Review Notes

- RACCOON is adapted from research code with attribution (arXiv:2501.11440,
  github.com/jonlin223/RACCOON-geocoding); its license and attribution must be preserved.
- New dependencies must be actively maintained, license-compatible, and justified in review per the
  project constitution.
- Run `uv run pip-audit` and `npm audit` before release.
