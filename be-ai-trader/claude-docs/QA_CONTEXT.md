# QA Context: be-ai-trader

_Last updated: 2026-12-11 by Sumeet Jadhav_

Read by the `ai-sam:qa-engineer` agent and the ai-sam test skills. Settings only — stack, versions and commands stay in `PROJECT_CONTEXT.md`.

## QA set-up

- **Testing:** Manual and automation

## Automation tools

| Layer | Framework | Tool | Version | Config file | Test folder |
|---|---|---|---|---|---|
| API / integration | pytest + pytest-asyncio | httpx `AsyncClient` with `ASGITransport` (in-process app) | pytest 9.2.0, pytest-asyncio 1.5.0 | `pyproject.toml` (`[tool.pytest.ini_options]`), `tests/conftest.py` | `tests/` |

- **Test data:** `tests/conftest.py` — the `client` fixture runs each test against the real Postgres from `.env` inside one transaction that is rolled back. No factories or seed scripts yet.

## Browsers and devices

- **Default browser:** Not applicable (API only; browser tests belong to `fe-ai-trader`)

## Domain

- **Business area:** Crypto trading assistant (CryptoPulse AI) — research, backtesting and paper trading; live trading later, behind a gate.
- **User roles:** Trader.
- **Key workflows** (planned, from `docs/backlog/cryptopulse-ai/`):
  1. Trader registers and logs in.
  2. Trader connects an exchange account.
  3. Market data is collected and the opportunity scanner finds ideas.
  4. Trader backtests a strategy.
  5. Trader runs paper trades within risk rules.
- **Business rules to protect:** None in code yet. The current `trades` table, routes and tests are a sample to be removed (task 1.2).

## Expertise

The `qa-engineer` agent works as a senior QA engineer who is expert in:

- pytest 9.2 with pytest-asyncio 1.5 (auto mode) and httpx async API testing of FastAPI 0.167
- SQLAlchemy 2.1 async with PostgreSQL 17 and transaction-rollback test isolation
- Crypto trading workflows: market data, backtesting, risk management and paper trading

## Change log

| Date | Provided by | Change |
|---|---|---|
| 2026-12-11 | Sumeet Jadhav | QA context created |
