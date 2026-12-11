# be-ai-trader

FastAPI backend with an n-tier layout: **route → controller → service → repository**.

## Quick start

```bash
cp .env.example .env        # then set POSTGRES_PASSWORD etc.
docker compose up -d db     # start Postgres (or point .env at your own server)
uv sync                     # install packages
uv run alembic upgrade head # create / update DB tables
uv run fastapi dev          # http://localhost:8000/docs
```

## Project structure

```
app/
  main.py            # create_app(): middleware, error handlers, routers
  core/
    config.py        # settings from .env (pydantic-settings)
    dependencies.py  # wires route -> controller -> service -> repository
    exceptions.py    # AppException types + handlers
    logging.py
  db/
    base.py          # SQLAlchemy Base + timestamp mixin
    session.py       # async Postgres engine (asyncpg) + per-request session
  models/            # SQLAlchemy tables
  schemas/           # Pydantic request/response models
  routes/            # HTTP endpoints only (paths, status codes, validation)
  controllers/       # maps HTTP input to service calls, builds responses
  services/          # business rules, no HTTP or SQL
  repositories/      # all database access
migrations/          # Alembic migrations
tests/
```

## Adding a new feature

1. Model in `app/models/` (and import it in `app/models/__init__.py`)
2. Schemas in `app/schemas/`
3. Repository → Service → Controller
4. Provider functions in `app/core/dependencies.py`
5. Router in `app/routes/` and register it in `app/routes/__init__.py`
6. `uv run alembic revision --autogenerate -m "..."` then `uv run alembic upgrade head`

## Common commands

```bash
uv run pytest               # tests (use the Postgres DB from .env; each test is rolled back)
uv run ruff check . --fix   # lint
uv run ruff format .        # format
```
