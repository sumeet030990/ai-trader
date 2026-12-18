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

## Exchange adapters

All exchange access goes through `ExchangeAdapter` in `app/exchanges/base.py`.

- `BinanceAdapter(MarketType.SPOT or FUTURES, mode=ExchangeMode.LIVE or DEMO, credentials=...)`.
- Public data (markets, ticker, order book, candles) needs no keys.
- Balance, orders and positions need keys. Placing or cancelling orders in `LIVE` mode is turned off.
- Use one adapter per process and close it (`async with`). Rate-limit waiting is per adapter.
- Contract tests call Binance for real and are not part of `uv run pytest`:

```bash
uv run pytest -m network    # public tests always; account tests need keys in .env
```

- `BINANCE_API_KEY` / `BINANCE_API_SECRET`: real-account keys. Tests only read balance and
  positions with them, never place orders. Turn withdrawals off on this key.
- `BINANCE_DEMO_API_KEY` / `BINANCE_DEMO_API_SECRET`: demo trading keys (pretend money, made at
  demo.binance.com). The order tests place, cancel and close small orders with them.

## Project structure

```
app/
  main.py            # create_app(): middleware, error handlers, routers
  core/
    config.py        # settings from .env (pydantic-settings)
    dependencies.py  # wires route -> controller -> service -> repository
    exceptions.py    # AppException types + handlers
    logging.py
  exchanges/         # exchange adapter interface and the Binance adapter (CCXT)
  db/
    base.py          # SQLAlchemy Base, BaseEntity (UUID id + UTC times) and mixins
    types.py         # exact decimal and UTC time column types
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

## Database rules

- **Ids and times:** start most tables from `BaseEntity` in `app/db/base.py`. It adds a UUID id and UTC `created_at` / `updated_at`. Needs Postgres 18 or newer.
- **Times:** always include a time zone, e.g. `datetime.now(UTC)`. Times without one are rejected.
- **Money and quantities:** use `Mapped[Decimal]`, stored as `NUMERIC(38, 18)`. Floats are rejected.
- **Audit log:** call `AuditService.record(...)`. It saves with your own change. Rows in `audit_logs` can't be changed or deleted, so never put secrets in `details`.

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
