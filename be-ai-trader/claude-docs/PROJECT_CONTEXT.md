# Project Context: be-ai-trader

_Last updated: 2026-12-20 by Sumeet Jadhav_

## Overview

The backend API for CryptoPulse AI, a crypto trading assistant. Built with FastAPI and PostgreSQL in an n-tier layout (route -> controller -> service -> repository). It will handle trader accounts, exchange connections, market data, an opportunity scanner, AI predictions, backtesting, strategies and signals, risk management and paper trading. Live trading comes later, behind a gate. ML code will live in a folder inside this repo.

- **Type:** API / backend service
- **Stage:** In development
- **Repository:** https://github.com/sumeet030990/ai-trader.git (this project is the `be-ai-trader/` folder)
- **QA context:** `claude-docs/QA_CONTEXT.md`
- **Project root:** `/Users/sumeetjadhav/Documents/Projects/ai-trader/be-ai-trader`

## System

- **Part of:** CryptoPulse AI — system map in `../SYSTEM_CONTEXT.md` (To be decided — not created yet)
- **Exposes:** REST API (JSON) used by `fe-ai-trader`. Contract is FastAPI's auto-generated OpenAPI at `/openapi.json` (docs at `/docs`).
- **Consumes:** No other ai-trader component yet. Binance APIs: REST through CCXT, WebSocket through CCXT or dedicated code (decided in 2.1) (spot and USDⓈ-M futures; Binance demo trading for tests), chosen in spike 1.1 (`docs/done/cryptopulse-ai/1-foundations/1.1-research-choose-the-first-exchange/1.1-recommendation-first-exchange.md`). CoinDCX is the fallback.

## Goal

Help a crypto trader find and test trade ideas safely. The backend gathers market data, scans for opportunities, makes AI predictions, backtests strategies, enforces risk rules and runs paper trading, so the trader can judge ideas without risking real money. Live trading is added later, only behind a gate.

## Tech stack

| Layer | Choice | Version |
|---|---|---|
| Full-stack preset | Custom (FastAPI backend; React frontend lives in `fe-ai-trader`) | — |
| Language(s) | Python | `>=3.13` |
| Frontend | None in this repo | — |
| Backend | FastAPI (`fastapi[standard]`), uvicorn | 0.167.0, 0.56.0 |
| Data access | SQLAlchemy (async) + asyncpg, Alembic migrations | 2.1.10, 0.32.0, 1.20.1 |
| Config / validation | pydantic, pydantic-settings | 2.14.4, 2.16.4 |
| Database | PostgreSQL (installed with Homebrew). TimescaleDB is planned in 3.1; 2.32.3 supports Postgres 15–18 only | 19 |
| Exchange access | ccxt | 4.5.97 |
| Background jobs | Celery (worker + beat), Redis (installed with Homebrew) | 5.7.0, 8.12.2 |
| Hosting / infra | Local development runs without Docker; production hosting To be decided | — |
| CI/CD | To be decided | — |
| Auth provider | To be decided | — |
| Testing | pytest, pytest-asyncio, httpx `AsyncClient` | 9.2.0, 1.5.0 |
| Lint / format | ruff | 0.17.7 |
| Package manager | uv | — |

Versions above are from `uv.lock` on 2026-12-11; the files below stay the source of truth.

## Dependency manifest files

These files are the source of truth for package versions. Paths are relative to the project root.

| File | Purpose |
|---|---|
| `pyproject.toml` | Python version, app and dev dependencies, pytest and ruff settings |
| `uv.lock` | Exact installed versions (lock file) |

## Commands

Run from the project root unless noted.

| Purpose | Command | Source |
|---|---|---|
| Install | `uv sync` | `README.md` |
| Run locally | Start Postgres and Redis (`brew services start ...`), then `uv run alembic upgrade head`, then `./scripts/dev.sh` (API, worker and beat; http://localhost:8000/docs) | `README.md` |
| Test | `uv run pytest`; single test: `uv run pytest tests/test_file.py::test_name`; exchange contract tests (real network): `uv run pytest -m network` | `README.md` |
| Lint / format | `uv run ruff check . --fix`; `uv run ruff format .` | `README.md` |
| Build | Not applicable | — |
| New migration | `uv run alembic revision --autogenerate -m "..."` | `README.md` |

- Tests use the real Postgres database from `.env`; each test runs in a transaction that is rolled back. Run `uv run alembic upgrade head` first.
- Required environment variables (names only, see `.env.example`): `APP_NAME`, `ENVIRONMENT`, `DEBUG`, `API_PREFIX`, `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DB_ECHO`, `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `REDIS_URL`, `HEARTBEAT_INTERVAL_SECONDS`, `CORS_ORIGINS`, `LOG_LEVEL`. Optional: `BINANCE_API_KEY`, `BINANCE_API_SECRET` (Binance real-account keys, read-only use in contract tests), `BINANCE_DEMO_API_KEY`, `BINANCE_DEMO_API_SECRET` (Binance demo trading keys, for the order contract tests).

## Dependency & version policy

When writing or changing code for this project:

1. **Read the manifest files listed above first** and use exactly the package and runtime versions they declare. Write code against those versions' APIs — do not use features from newer versions, and do not upgrade or downgrade a package unless asked.
2. **Prefer the lock file** (`uv.lock`) for the exact installed version; use the manifest's range otherwise.
3. **Adding a new package:** add it with `uv add` (or `uv add --dev` for dev tools), and pick the latest stable version that is compatible with the versions already in use.
4. **No manifest provided, or a package not listed in any manifest:** use the **latest stable release** of that package (no alpha, beta, RC, preview or nightly builds). Check the package registry for the current version at the time the code is written, rather than relying on memory, and record the chosen version in a manifest file once one exists.
5. If a listed manifest file is missing or moved, stop and ask the user before assuming versions.
6. **Shared packages:** if the system context lists a package under **Shared dependencies**, the manifest it names there wins over this repo's manifest. Ask before changing that package's version here.

## Conventions

- **Layers:** route -> controller -> service -> repository.
  - `app/routes/` — HTTP endpoints only (paths, status codes, validation).
  - `app/controllers/` — maps HTTP input to service calls, builds responses.
  - `app/services/` — business rules; no HTTP or SQL.
  - `app/repositories/` — all database access.
  - `app/exchanges/` — exchange adapters (one interface, one class per exchange); services and jobs call them.
  - `app/worker/` — Celery app, schedule and jobs; jobs call services, like controllers do.
- **Wiring:** provider functions in `app/core/dependencies.py`.
- **Adding a feature:**
  1. Model in `app/models/` and import it in `app/models/__init__.py`.
  2. Schemas in `app/schemas/`.
  3. Repository -> Service -> Controller.
  4. Provider functions in `app/core/dependencies.py`.
  5. Router in `app/routes/`, registered in `app/routes/__init__.py`.
  6. Alembic autogenerate migration, then `upgrade head`.
- **Errors:** `AppException` types and handlers in `app/core/exceptions.py`.
- **Lint:** ruff, line length 100, target `py313`, rules `E, F, I, B, UP, SIM`; `migrations/versions` excluded.
- **Backlog:** tickets live in `docs/backlog/cryptopulse-ai/`.
- **Exchange keys:** one user (the owner). Binance keys are read from settings (`.env` locally, the host's secret manager in production), never stored in the database, never logged or returned (spike 2.2).

## Change log

Who provided or changed these details, so they can be verified later. Add a row on every create or update; never remove old rows.

| Date | Provided by | Change |
|---|---|---|
| 2026-12-11 | Sumeet Jadhav | Initial context created |
| 2026-12-11 | Sumeet Jadhav (spike 1.1) | Consumes: first exchange set to Binance (REST via CCXT; WebSocket via CCXT or dedicated code); CoinDCX fallback |
| 2026-12-16 | Sumeet Jadhav (task 1.3) | No Docker for local development; added Redis and Celery; Postgres 19 locally; TimescaleDB moved to 3.1 |
| 2026-12-18 | Sumeet Jadhav (task 2.1) | Added ccxt and `app/exchanges/`; Binance demo trading for tests; network contract test command |
| 2026-12-20 | Sumeet Jadhav (spike 2.2) | One user; exchange keys stay in settings, never in the database; no key-management service |
