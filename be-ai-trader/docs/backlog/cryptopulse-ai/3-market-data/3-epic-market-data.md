# 3 Market data

- **Type:** Epic
- **Story points:** 39 (sum of its tickets)
- **Source:** CryptoPulse_AI_Technical_Specification.docx — section 6.1, 10, 11 (Market and intelligence), 13 (Sprint 2)

### Goal
- Collect and show prices, candles, trades and order books for at least 50 pairs.

### Why it matters
- The scanner, AI models, backtests and paper trading all run on this data.

### In scope
- [3.1 Create market data tables as TimescaleDB hypertables](3.1-create-market-data-tables-as-timescaledb/3.1-task-create-market-data-tables-as-timescaledb.md) — Task, 5 pts
- [3.2 Trader can see supported pairs and live prices](3.2-trader-can-see-supported-pairs-and-live-prices/3.2-story-trader-can-see-supported-pairs-and-live-prices.md) — Story, 5 pts
- [3.3 Collect candles, trades and order books for at least 50 pairs](3.3-collect-candles-trades-and-order-books-for-at/3.3-task-collect-candles-trades-and-order-books-for-at.md) — Task, 8 pts
- [3.4 Load historical market data and track gaps](3.4-load-historical-market-data-and-track-gaps/3.4-task-load-historical-market-data-and-track-gaps.md) — Task, 5 pts
- [3.5 Trader can view a pair's price chart and order book](3.5-trader-can-view-a-pair-s-price-chart-and-order/3.5-story-trader-can-view-a-pair-s-price-chart-and-order.md) — Story, 5 pts
- [3.6 Trader can see a market overview](3.6-trader-can-see-a-market-overview/3.6-story-trader-can-see-a-market-overview.md) — Story, 3 pts
- [3.7 System collects futures funding rate, open interest and liquidations](3.7-system-collects-futures-funding-rate-open/3.7-story-system-collects-futures-funding-rate-open.md) — Story, 8 pts

### Out of scope
- Whale / on-chain data and social sentiment (spec: Later).

### How we'll measure success
- At least 50 selected pairs are collected, subject to exchange rate limits.
- Data freshness is tracked per pair.
