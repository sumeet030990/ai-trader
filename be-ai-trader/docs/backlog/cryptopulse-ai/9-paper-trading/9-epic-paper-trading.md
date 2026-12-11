# 9 Paper trading

- **Type:** Epic
- **Story points:** 32 (sum of its tickets)
- **Source:** CryptoPulse_AI_Technical_Specification.docx — section 8.1, 8.2, 8.3, 8.5, 10, 11 (Trading), 13 (Sprint 5)

### Goal
- Simulate spot and futures orders, fills and positions, with manual approval.

### Why it matters
- Paper trading is the default operating mode for the first release (spec section 2).

### In scope
- [9.1 Create order, position and trade tables for spot and futures](9.1-create-order-position-and-trade-tables-for-spot/9.1-task-create-order-position-and-trade-tables-for-spot.md) — Task, 3 pts
- [9.2 Paper exchange simulates fills with fees and slippage](9.2-paper-exchange-simulates-fills-with-fees-and/9.2-story-paper-exchange-simulates-fills-with-fees-and.md) — Story, 8 pts
- [9.3 Trader can submit a manual paper order](9.3-trader-can-submit-a-manual-paper-order/9.3-story-trader-can-submit-a-manual-paper-order.md) — Story, 5 pts
- [9.4 Trader can approve a signal in manual mode](9.4-trader-can-approve-a-signal-in-manual-mode/9.4-story-trader-can-approve-a-signal-in-manual-mode.md) — Story, 3 pts
- [9.5 Trader can see and cancel orders](9.5-trader-can-see-and-cancel-orders/9.5-story-trader-can-see-and-cancel-orders.md) — Story, 5 pts
- [9.6 Trader can see open positions and close one](9.6-trader-can-see-open-positions-and-close-one/9.6-story-trader-can-see-open-positions-and-close-one.md) — Story, 5 pts
- [9.7 Trader can see trade history with fees and P&L](9.7-trader-can-see-trade-history-with-fees-and-p-l/9.7-story-trader-can-see-trade-history-with-fees-and-p-l.md) — Story, 3 pts

### Out of scope
- Real-money orders (see epic 11).

### How we'll measure success
- Orders, fills, fees, P&L and risk events are tracked for spot and futures paper trades.
