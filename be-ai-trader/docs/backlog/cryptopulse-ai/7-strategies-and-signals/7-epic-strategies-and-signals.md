# 7 Strategies and signals

- **Type:** Epic
- **Story points:** 16 (sum of its tickets)
- **Source:** CryptoPulse_AI_Technical_Specification.docx — section 5, 7.4, 8.1, 10, 11 (Trading, Strategies)

### Goal
- Let traders configure strategies and get explainable BUY / SELL / HOLD signals.

### Why it matters
- Signals are the product's main output and the input to every trading mode.

### In scope
- [7.1 Trader can create, edit, enable and disable strategies](7.1-trader-can-create-edit-enable-and-disable/7.1-story-trader-can-create-edit-enable-and-disable.md) — Story, 5 pts
- [7.2 System generates explainable BUY, SELL and HOLD signals](7.2-system-generates-explainable-buy-sell-and-hold/7.2-story-system-generates-explainable-buy-sell-and-hold.md) — Story, 8 pts
- [7.3 Trader can see live signals](7.3-trader-can-see-live-signals/7.3-story-trader-can-see-live-signals.md) — Story, 3 pts

### Out of scope
- The ML model placing orders directly (spec forbids it).

### How we'll measure success
- Every signal shows its evidence, model version and timestamp.
