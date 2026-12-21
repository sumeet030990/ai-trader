# Backlog: CryptoPulse AI

- **Source:** CryptoPulse_AI_Technical_Specification.docx (version 1.0)
- **Totals:** 11 epics, 36 stories, 20 tasks, 4 spikes, 110 sub-tasks — 288 points (2.4 dropped and 2.3 shrunk after spike 2.2) (suggested; the team confirms them)
- **Decisions taken while building it:**
  - Frontend stays on React + Bootstrap (spec says MUI).
  - Keep the two repos, be-ai-trader and fe-ai-trader. ML code goes in a folder inside be-ai-trader.
  - Live trading is a gated later epic (11).
  - Spike 2.2: one user, Binance key in `.env` or the host's secret manager, never in the database — see [2.2 Recommendation](../../done/cryptopulse-ai/2-exchange-connection-and-account-settings/2.2-research-how-to-encrypt-exchange-credentials/2.2-recommendation-credential-storage.md).
  - Spike 1.1 chose Binance as the first exchange (CoinDCX as fallback) — see [1.1 Recommendation](../../done/cryptopulse-ai/1-foundations/1.1-research-choose-the-first-exchange/1.1-recommendation-first-exchange.md).
- **Defaults used:**
  - Acceptance criteria are checklists.
  - Sub-task tags are `[FE]` `[BE]` `[DB]` `[ML]` `[QA]`. Celery workers count as `[BE]`.
  - The kill switch follows section 15.
  - Phase 2 futures data (3.7) comes after the MVP.
- **Sprint planning:** not done here — the team plans sprints from this order.

## Epics

- [1 Foundations](1-foundations/1-epic-foundations.md) — 33 pts
- [2 Exchange connection and account settings](2-exchange-connection-and-account-settings/2-epic-exchange-connection-and-account-settings.md) — 18 pts
- [3 Market data](3-market-data/3-epic-market-data.md) — 39 pts
- [4 Intelligence and opportunity scanner](4-intelligence-and-opportunity-scanner/4-epic-intelligence-and-opportunity-scanner.md) — 31 pts
- [5 AI predictions](5-ai-predictions/5-epic-ai-predictions.md) — 30 pts
- [6 Backtesting](6-backtesting/6-epic-backtesting.md) — 13 pts
- [7 Strategies and signals](7-strategies-and-signals/7-epic-strategies-and-signals.md) — 16 pts
- [8 Risk management](8-risk-management/8-epic-risk-management.md) — 18 pts
- [9 Paper trading](9-paper-trading/9-epic-paper-trading.md) — 32 pts
- [10 Automation and hardening](10-automation-and-hardening/10-epic-automation-and-hardening.md) — 37 pts
- [11 Live trading (gated, later)](11-live-trading-gated-later/11-epic-live-trading-gated-later.md) — 21 pts

## Build order

| Order | No. | Ticket | Type | Epic | Points | Depends on |
|---|---|---|---|---|---|---|
| 1 | 1.1 | [Research: choose the first exchange](../../done/cryptopulse-ai/1-foundations/1.1-research-choose-the-first-exchange/1.1-spike-research-choose-the-first-exchange.md) | Spike | 1 Foundations | 2 | — |
| 2 | 1.2 | [Remove the sample trades table, routes and tests](../../done/cryptopulse-ai/1-foundations/1.2-remove-the-sample-trades-table-routes-and-tests/1.2-task-remove-the-sample-trades-table-routes-and-tests.md) | Task | 1 Foundations | 1 | — |
| 3 | 1.3 | [Add TimescaleDB, Redis, Celery and a backend Dockerfile to Docker Compose](../../done/cryptopulse-ai/1-foundations/1.3-add-timescaledb-redis-celery-and-a-backend/1.3-task-add-timescaledb-redis-celery-and-a-backend.md) | Task | 1 Foundations | 5 | — |
| 4 | 1.4 | [Set shared database rules: UUID ids, UTC times, decimals and audit log](../../done/cryptopulse-ai/1-foundations/1.4-set-shared-database-rules-uuid-ids-utc-times/1.4-task-set-shared-database-rules-uuid-ids-utc-times.md) | Task | 1 Foundations | 3 | 1.2, 1.3 |
| 5 | 1.5 | [Trader can register and log in](../../done/cryptopulse-ai/1-foundations/1.5-trader-can-register-and-log-in/1.5-story-trader-can-register-and-log-in.md) | Story | 1 Foundations | 8 | 1.4 |
| 6 | 1.6 | [Logged-in trader sees the CryptoPulse app shell](1-foundations/1.6-logged-in-trader-sees-the-cryptopulse-app-shell/1.6-story-logged-in-trader-sees-the-cryptopulse-app-shell.md) | Story | 1 Foundations | 3 | 1.5 |
| 7 | 1.7 | [Set up CI pipelines for both repos](1-foundations/1.7-set-up-ci-pipelines-for-both-repos/1.7-task-set-up-ci-pipelines-for-both-repos.md) | Task | 1 Foundations | 5 | 1.3 |
| 8 | 1.8 | [Add structured logs, health checks, metrics and error tracking](1-foundations/1.8-add-structured-logs-health-checks-metrics-and/1.8-task-add-structured-logs-health-checks-metrics-and.md) | Task | 1 Foundations | 3 | 1.3 |
| 9 | 1.9 | [Add a logged-in WebSocket channel for live updates](1-foundations/1.9-add-a-logged-in-websocket-channel-for-live-updates/1.9-task-add-a-logged-in-websocket-channel-for-live-updates.md) | Task | 1 Foundations | 3 | 1.5 |
| 10 | 2.1 | [Build the exchange adapter interface and the first adapter](../../done/cryptopulse-ai/2-exchange-connection-and-account-settings/2.1-build-the-exchange-adapter-interface-and-the/2.1-task-build-the-exchange-adapter-interface-and-the.md) | Task | 2 Exchange connection and account settings | 8 | 1.1, 1.3 |
| 11 | 3.1 | [Create market data tables as TimescaleDB hypertables](3-market-data/3.1-create-market-data-tables-as-timescaledb/3.1-task-create-market-data-tables-as-timescaledb.md) | Task | 3 Market data | 5 | 1.4 |
| 12 | 3.2 | [Trader can see supported pairs and live prices](3-market-data/3.2-trader-can-see-supported-pairs-and-live-prices/3.2-story-trader-can-see-supported-pairs-and-live-prices.md) | Story | 3 Market data | 5 | 2.1, 3.1, 1.9 |
| 13 | 3.3 | [Collect candles, trades and order books for at least 50 pairs](3-market-data/3.3-collect-candles-trades-and-order-books-for-at/3.3-task-collect-candles-trades-and-order-books-for-at.md) | Task | 3 Market data | 8 | 2.1, 3.1 |
| 14 | 3.4 | [Load historical market data and track gaps](3-market-data/3.4-load-historical-market-data-and-track-gaps/3.4-task-load-historical-market-data-and-track-gaps.md) | Task | 3 Market data | 5 | 3.3 |
| 15 | 3.5 | [Trader can view a pair's price chart and order book](3-market-data/3.5-trader-can-view-a-pair-s-price-chart-and-order/3.5-story-trader-can-view-a-pair-s-price-chart-and-order.md) | Story | 3 Market data | 5 | 3.3, 1.6 |
| 16 | 3.6 | [Trader can see a market overview](3-market-data/3.6-trader-can-see-a-market-overview/3.6-story-trader-can-see-a-market-overview.md) | Story | 3 Market data | 3 | 3.3, 1.6 |
| 17 | 4.1 | [Build the technical indicators module](4-intelligence-and-opportunity-scanner/4.1-build-the-technical-indicators-module/4.1-task-build-the-technical-indicators-module.md) | Task | 4 Intelligence and opportunity scanner | 5 | 3.4 |
| 18 | 4.2 | [System detects unusual volume](4-intelligence-and-opportunity-scanner/4.2-system-detects-unusual-volume/4.2-story-system-detects-unusual-volume.md) | Story | 4 Intelligence and opportunity scanner | 5 | 4.1 |
| 19 | 4.3 | [System measures buying and selling pressure](4-intelligence-and-opportunity-scanner/4.3-system-measures-buying-and-selling-pressure/4.3-story-system-measures-buying-and-selling-pressure.md) | Story | 4 Intelligence and opportunity scanner | 5 | 4.1 |
| 20 | 4.4 | [System calculates the opportunity score](4-intelligence-and-opportunity-scanner/4.4-system-calculates-the-opportunity-score/4.4-story-system-calculates-the-opportunity-score.md) | Story | 4 Intelligence and opportunity scanner | 8 | 4.2, 4.3 |
| 21 | 4.5 | [Trader can see ranked opportunities in the scanner](4-intelligence-and-opportunity-scanner/4.5-trader-can-see-ranked-opportunities-in-the-scanner/4.5-story-trader-can-see-ranked-opportunities-in-the-scanner.md) | Story | 4 Intelligence and opportunity scanner | 5 | 4.4, 1.9, 1.6 |
| 22 | 4.6 | [Trader can see a pair's detailed analysis](4-intelligence-and-opportunity-scanner/4.6-trader-can-see-a-pair-s-detailed-analysis/4.6-story-trader-can-see-a-pair-s-detailed-analysis.md) | Story | 4 Intelligence and opportunity scanner | 3 | 4.5 |
| 23 | 5.1 | [Build the ML feature pipeline](5-ai-predictions/5.1-build-the-ml-feature-pipeline/5.1-task-build-the-ml-feature-pipeline.md) | Task | 5 AI predictions | 5 | 4.2, 4.3 |
| 24 | 5.2 | [Research: where to store model files](5-ai-predictions/5.2-research-where-to-store-model-files/5.2-spike-research-where-to-store-model-files.md) | Spike | 5 AI predictions | 1 | 1.3 |
| 25 | 5.3 | [Build labelled datasets for 15, 30 and 60 minute horizons](5-ai-predictions/5.3-build-labelled-datasets-for-15-30-and-60-minute/5.3-task-build-labelled-datasets-for-15-30-and-60-minute.md) | Task | 5 AI predictions | 5 | 5.1 |
| 26 | 5.4 | [Team can train and compare baseline models](5-ai-predictions/5.4-team-can-train-and-compare-baseline-models/5.4-story-team-can-train-and-compare-baseline-models.md) | Story | 5 AI predictions | 8 | 5.3 |
| 27 | 5.5 | [Add the model version registry](5-ai-predictions/5.5-add-the-model-version-registry/5.5-task-add-the-model-version-registry.md) | Task | 5 AI predictions | 3 | 5.2, 5.4 |
| 28 | 5.6 | [Trader can see AI predictions with model version](5-ai-predictions/5.6-trader-can-see-ai-predictions-with-model-version/5.6-story-trader-can-see-ai-predictions-with-model-version.md) | Story | 5 AI predictions | 5 | 5.5, 1.9 |
| 29 | 5.7 | [Trader can see model status and prediction performance](5-ai-predictions/5.7-trader-can-see-model-status-and-prediction/5.7-story-trader-can-see-model-status-and-prediction.md) | Story | 5 AI predictions | 3 | 5.6 |
| 30 | 6.1 | [Team can run a historical backtest with costs](6-backtesting/6.1-team-can-run-a-historical-backtest-with-costs/6.1-story-team-can-run-a-historical-backtest-with-costs.md) | Story | 6 Backtesting | 8 | 5.4 |
| 31 | 6.2 | [Trader can view backtest results](6-backtesting/6.2-trader-can-view-backtest-results/6.2-story-trader-can-view-backtest-results.md) | Story | 6 Backtesting | 5 | 6.1, 1.6 |
| 32 | 2.2 | [Research: how to encrypt exchange credentials](../../done/cryptopulse-ai/2-exchange-connection-and-account-settings/2.2-research-how-to-encrypt-exchange-credentials/2.2-spike-research-how-to-encrypt-exchange-credentials.md) | Spike | 2 Exchange connection and account settings | 2 | 1.3 |
| 33 | 2.3 | [Trader can check the configured exchange key](2-exchange-connection-and-account-settings/2.3-trader-can-connect-an-exchange-account/2.3-story-trader-can-connect-an-exchange-account.md) | Story | 2 Exchange connection and account settings | 5 | 2.1, 2.2, 1.6 |
| 34 | 2.4 | [Dropped — Trader can list, re-test and disconnect exchange accounts](2-exchange-connection-and-account-settings/2.4-trader-can-list-re-test-and-disconnect-exchange/2.4-story-trader-can-list-re-test-and-disconnect-exchange.md) | Story | 2 Exchange connection and account settings | 0 | 2.3 |
| 35 | 2.5 | [Trader can set trading preferences and trading mode](2-exchange-connection-and-account-settings/2.5-trader-can-set-trading-preferences-and-trading/2.5-story-trader-can-set-trading-preferences-and-trading.md) | Story | 2 Exchange connection and account settings | 3 | 1.6 |
| 36 | 7.1 | [Trader can create, edit, enable and disable strategies](7-strategies-and-signals/7.1-trader-can-create-edit-enable-and-disable/7.1-story-trader-can-create-edit-enable-and-disable.md) | Story | 7 Strategies and signals | 5 | 1.6 |
| 37 | 8.1 | [Trader can set risk limits and capital allocation](8-risk-management/8.1-trader-can-set-risk-limits-and-capital-allocation/8.1-story-trader-can-set-risk-limits-and-capital-allocation.md) | Story | 8 Risk management | 5 | 2.5 |
| 38 | 7.2 | [System generates explainable BUY, SELL and HOLD signals](7-strategies-and-signals/7.2-system-generates-explainable-buy-sell-and-hold/7.2-story-system-generates-explainable-buy-sell-and-hold.md) | Story | 7 Strategies and signals | 8 | 4.4, 5.6, 7.1, 8.1 |
| 39 | 7.3 | [Trader can see live signals](7-strategies-and-signals/7.3-trader-can-see-live-signals/7.3-story-trader-can-see-live-signals.md) | Story | 7 Strategies and signals | 3 | 7.2 |
| 40 | 8.2 | [Risk engine approves or rejects every trade proposal](8-risk-management/8.2-risk-engine-approves-or-rejects-every-trade/8.2-story-risk-engine-approves-or-rejects-every-trade.md) | Story | 8 Risk management | 8 | 8.1, 7.2 |
| 41 | 8.3 | [Risk engine applies futures-specific checks](8-risk-management/8.3-risk-engine-applies-futures-specific-checks/8.3-story-risk-engine-applies-futures-specific-checks.md) | Story | 8 Risk management | 5 | 8.2 |
| 42 | 9.1 | [Create order, position and trade tables for spot and futures](9-paper-trading/9.1-create-order-position-and-trade-tables-for-spot/9.1-task-create-order-position-and-trade-tables-for-spot.md) | Task | 9 Paper trading | 3 | 1.4 |
| 43 | 9.2 | [Paper exchange simulates fills with fees and slippage](9-paper-trading/9.2-paper-exchange-simulates-fills-with-fees-and/9.2-story-paper-exchange-simulates-fills-with-fees-and.md) | Story | 9 Paper trading | 8 | 9.1, 2.1 |
| 44 | 9.3 | [Trader can submit a manual paper order](9-paper-trading/9.3-trader-can-submit-a-manual-paper-order/9.3-story-trader-can-submit-a-manual-paper-order.md) | Story | 9 Paper trading | 5 | 9.2, 8.2 |
| 45 | 9.4 | [Trader can approve a signal in manual mode](9-paper-trading/9.4-trader-can-approve-a-signal-in-manual-mode/9.4-story-trader-can-approve-a-signal-in-manual-mode.md) | Story | 9 Paper trading | 3 | 9.3, 7.3 |
| 46 | 9.5 | [Trader can see and cancel orders](9-paper-trading/9.5-trader-can-see-and-cancel-orders/9.5-story-trader-can-see-and-cancel-orders.md) | Story | 9 Paper trading | 5 | 9.3, 1.9 |
| 47 | 9.6 | [Trader can see open positions and close one](9-paper-trading/9.6-trader-can-see-open-positions-and-close-one/9.6-story-trader-can-see-open-positions-and-close-one.md) | Story | 9 Paper trading | 5 | 9.2, 1.9 |
| 48 | 9.7 | [Trader can see trade history with fees and P&L](9-paper-trading/9.7-trader-can-see-trade-history-with-fees-and-p-l/9.7-story-trader-can-see-trade-history-with-fees-and-p-l.md) | Story | 9 Paper trading | 3 | 9.2 |
| 49 | 10.1 | [System runs enabled strategies automatically in paper mode](10-automation-and-hardening/10.1-system-runs-enabled-strategies-automatically-in/10.1-story-system-runs-enabled-strategies-automatically-in.md) | Story | 10 Automation and hardening | 8 | 9.4, 8.3 |
| 50 | 10.2 | [Trader can use the kill switch](10-automation-and-hardening/10.2-trader-can-use-the-kill-switch/10.2-story-trader-can-use-the-kill-switch.md) | Story | 10 Automation and hardening | 5 | 10.1 |
| 51 | 10.3 | [Orders handle timeouts, retries and rate limits safely](10-automation-and-hardening/10.3-orders-handle-timeouts-retries-and-rate-limits/10.3-story-orders-handle-timeouts-retries-and-rate-limits.md) | Story | 10 Automation and hardening | 5 | 9.5 |
| 52 | 10.4 | [System reconciles balances, orders and positions](10-automation-and-hardening/10.4-system-reconciles-balances-orders-and-positions/10.4-story-system-reconciles-balances-orders-and-positions.md) | Story | 10 Automation and hardening | 5 | 10.3 |
| 53 | 10.5 | [Complete the audit trail](10-automation-and-hardening/10.5-complete-the-audit-trail/10.5-task-complete-the-audit-trail.md) | Task | 10 Automation and hardening | 3 | 10.1 |
| 54 | 10.6 | [Add per-user and per-strategy rate limits and access checks](10-automation-and-hardening/10.6-add-per-user-and-per-strategy-rate-limits-and/10.6-task-add-per-user-and-per-strategy-rate-limits-and.md) | Task | 10 Automation and hardening | 3 | 10.1 |
| 55 | 10.7 | [Add monitoring alerts for data, workers and trading](10-automation-and-hardening/10.7-add-monitoring-alerts-for-data-workers-and-trading/10.7-task-add-monitoring-alerts-for-data-workers-and-trading.md) | Task | 10 Automation and hardening | 3 | 1.8, 10.4 |
| 56 | 10.8 | [Write end-to-end release tests for the MVP flows](10-automation-and-hardening/10.8-write-end-to-end-release-tests-for-the-mvp-flows/10.8-task-write-end-to-end-release-tests-for-the-mvp-flows.md) | Task | 10 Automation and hardening | 5 | 10.2, 10.4 |
| 57 | 3.7 | [System collects futures funding rate, open interest and liquidations](3-market-data/3.7-system-collects-futures-funding-rate-open/3.7-story-system-collects-futures-funding-rate-open.md) | Story | 3 Market data | 8 | 3.3 |
| 58 | 11.1 | [Research: legal, tax and exchange terms before live trading](11-live-trading-gated-later/11.1-research-legal-tax-and-exchange-terms-before-live/11.1-spike-research-legal-tax-and-exchange-terms-before-live.md) | Spike | 11 Live trading (gated, later) | 2 | 1.1 |
| 59 | 11.2 | [Separate paper and live credentials and environments](11-live-trading-gated-later/11.2-separate-paper-and-live-credentials-and/11.2-task-separate-paper-and-live-credentials-and.md) | Task | 11 Live trading (gated, later) | 3 | 2.3 |
| 60 | 11.3 | [Trader can place small manual live orders](11-live-trading-gated-later/11.3-trader-can-place-small-manual-live-orders/11.3-story-trader-can-place-small-manual-live-orders.md) | Story | 11 Live trading (gated, later) | 8 | 11.1, 11.2, 10.8 |
| 61 | 11.4 | [System runs automated live trading after validation](11-live-trading-gated-later/11.4-system-runs-automated-live-trading-after/11.4-story-system-runs-automated-live-trading-after.md) | Story | 11 Live trading (gated, later) | 8 | 11.3 |

## Already built

- FastAPI app setup with routes → controllers → services → repositories — `be-ai-trader/app/main.py`
- `/api` base path and environment settings — `be-ai-trader/app/core/config.py`
- Alembic migrations, pytest and ruff — `be-ai-trader/migrations/`, `be-ai-trader/pyproject.toml`

## Out of scope

- Reinforcement learning and autonomous model self-modification — section 2
- Native mobile app — section 2
- Social sentiment, whale and on-chain data — sections 2, 6.1 (Later)
- Unsupervised live futures trading with high leverage — section 2
- LSTM / deep learning — section 7.1 (future experiment)
- Node.js / NestJS backend — section 4
- A second exchange — section 2 (added incrementally later)
- Switching to MUI and to the spec's single-repo layout — team decision (sections 4, 12)

## Open questions

| Question | Section | Blocks |
|---|---|---|
| Spec says MUI; team keeps Bootstrap. Confirm with the product owner. | 4 | Nothing |
| Spec's single-repo layout versus the current two repos. | 12 | Nothing |
| Which 50 pairs to scan, and how they are chosen. | 13 | 3.3 |
| Which technical indicators to build. | 5, 6 | 4.1 |
| What counts as "unusual" volume (threshold). | 6.1 | 4.2 |
| How to handle the 40% of score weight with no MVP data (whale, sentiment, futures). | 6.2 | 4.4 |
| Default positive return threshold for prediction labels. | 7.2 | 5.3 |
| Fee, slippage and fill-model values for backtests and paper fills. | 7.3 | 6.1, 9.2 |
| Backtest API endpoints (not listed). | 11 | 6.2 |
| Market overview contents (not described). | 11 | 3.6 |
| Strategy configuration fields. | 5 | 7.1 |
| Keys with withdrawal permission: block or warn? | 8.5, 15 | 2.3 |
| Access and refresh token lifetimes. | 11 | 1.5 |
| Kill switch scope: section 11 says "disable new automated execution"; sections 8.4 and 15 say "block new orders and cancel open orders". | 8.4, 11, 15 | 10.2 |
| Live-trading validation gate criteria and the size cap for "small" orders. | 2, 16 | 11.3, 11.4 |
| Is there an admin role that manages supported exchanges and pairs? | 3 | Nothing |
| Hosting target, market-data retention period and monitoring tool choice. | 14 | Nothing |
