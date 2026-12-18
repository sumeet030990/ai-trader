# 2 Exchange connection and account settings

- **Type:** Epic
- **Story points:** 24 (sum of its tickets)
- **Source:** CryptoPulse_AI_Technical_Specification.docx — section 3, 9, 10, 11 (Exchange accounts), 15

### Goal
- Connect to the first exchange through a common adapter, and let traders connect their own exchange account and set preferences.

### Why it matters
- Market data, paper trading and later live trading all go through the exchange adapter.

### In scope
- [2.1 Build the exchange adapter interface and the first adapter](../../../done/cryptopulse-ai/2-exchange-connection-and-account-settings/2.1-build-the-exchange-adapter-interface-and-the/2.1-task-build-the-exchange-adapter-interface-and-the.md) — Task, 8 pts
- [2.2 Research: how to encrypt exchange credentials](2.2-research-how-to-encrypt-exchange-credentials/2.2-spike-research-how-to-encrypt-exchange-credentials.md) — Spike, 2 pts
- [2.3 Trader can connect an exchange account](2.3-trader-can-connect-an-exchange-account/2.3-story-trader-can-connect-an-exchange-account.md) — Story, 8 pts
- [2.4 Trader can list, re-test and disconnect exchange accounts](2.4-trader-can-list-re-test-and-disconnect-exchange/2.4-story-trader-can-list-re-test-and-disconnect-exchange.md) — Story, 3 pts
- [2.5 Trader can set trading preferences and trading mode](2.5-trader-can-set-trading-preferences-and-trading/2.5-story-trader-can-set-trading-preferences-and-trading.md) — Story, 3 pts

### Out of scope
- Adding a second exchange (spec: add others incrementally, later).

### How we'll measure success
- The adapter passes its tests against the chosen exchange's test or public endpoints.
- No exchange credential is stored in plain text.
