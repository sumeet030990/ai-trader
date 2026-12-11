# 8 Risk management

- **Type:** Epic
- **Story points:** 18 (sum of its tickets)
- **Source:** CryptoPulse_AI_Technical_Specification.docx — section 8.3, 8.4, 11 (Strategies and risk), 15

### Goal
- Check every proposed trade on the server against configurable capital and risk limits.

### Why it matters
- The risk layer has final authority over every trade.

### In scope
- [8.1 Trader can set risk limits and capital allocation](8.1-trader-can-set-risk-limits-and-capital-allocation/8.1-story-trader-can-set-risk-limits-and-capital-allocation.md) — Story, 5 pts
- [8.2 Risk engine approves or rejects every trade proposal](8.2-risk-engine-approves-or-rejects-every-trade/8.2-story-risk-engine-approves-or-rejects-every-trade.md) — Story, 8 pts
- [8.3 Risk engine applies futures-specific checks](8.3-risk-engine-applies-futures-specific-checks/8.3-story-risk-engine-applies-futures-specific-checks.md) — Story, 5 pts

### Out of scope
- High-leverage futures trading.

### How we'll measure success
- No order is placed without a passing risk check; every rejection is saved as a risk event.
