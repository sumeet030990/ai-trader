# be-ai-trader

FastAPI backend with an n-tier layout: **route → controller → service → repository**.

## Quick start

```bash
# One-time set-up (macOS, no Docker needed)
brew install postgresql@19 redis
brew services start postgresql@19
brew services start redis
cp .env.example .env        # then set POSTGRES_USER, POSTGRES_PASSWORD etc.
createdb ai_trader          # use the same name as POSTGRES_DB

# Each time you pull new code
uv sync                     # install packages
uv run alembic upgrade head # create / update DB tables

# Start the API, worker and scheduler together (Ctrl+C stops all three)
./scripts/dev.sh            # http://localhost:8000/docs
```

## Background jobs

Celery runs slow or timed work outside the API. Redis holds the queue of jobs.

- **Worker** runs the jobs. **Beat** (the scheduler) starts them on time. Run only one beat, or jobs run twice.
- Add a job in `app/worker/tasks.py`. If it runs on a timer, also add it to `beat_schedule` in `app/worker/celery_app.py`.
- The sample `heartbeat` job logs `Worker heartbeat` every `HEARTBEAT_INTERVAL_SECONDS`.
- Restart `./scripts/dev.sh` after changing a job. Only the API reloads by itself.

To run one part on its own:

```bash
uv run fastapi dev
uv run celery -A app.worker.celery_app worker
uv run celery -A app.worker.celery_app beat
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
  worker/            # Celery app, schedule and background jobs
migrations/          # Alembic migrations
scripts/dev.sh       # starts the API, worker and scheduler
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
