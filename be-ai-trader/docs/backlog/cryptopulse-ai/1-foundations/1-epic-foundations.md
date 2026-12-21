# 1 Foundations

- **Type:** Epic
- **Story points:** 33 (sum of its tickets)
- **Source:** CryptoPulse_AI_Technical_Specification.docx — section 4, 5, 10, 12, 13 (Sprint 1), 14

### Goal
- Give both repos the shared set-up every feature needs: infrastructure, data rules, login, CI and monitoring.

### Why it matters
- Every later epic depends on login, the database rules, background workers and live updates.

### In scope
- [1.1 Research: choose the first exchange](../../../done/cryptopulse-ai/1-foundations/1.1-research-choose-the-first-exchange/1.1-spike-research-choose-the-first-exchange.md) — Spike, 2 pts
- [1.2 Remove the sample trades table, routes and tests](../../../done/cryptopulse-ai/1-foundations/1.2-remove-the-sample-trades-table-routes-and-tests/1.2-task-remove-the-sample-trades-table-routes-and-tests.md) — Task, 1 pts
- [1.3 Add TimescaleDB, Redis, Celery and a backend Dockerfile to Docker Compose](../../../done/cryptopulse-ai/1-foundations/1.3-add-timescaledb-redis-celery-and-a-backend/1.3-task-add-timescaledb-redis-celery-and-a-backend.md) — Task, 5 pts
- [1.4 Set shared database rules: UUID ids, UTC times, decimals and audit log](../../../done/cryptopulse-ai/1-foundations/1.4-set-shared-database-rules-uuid-ids-utc-times/1.4-task-set-shared-database-rules-uuid-ids-utc-times.md) — Task, 3 pts
- [1.5 Trader can register and log in](../../../done/cryptopulse-ai/1-foundations/1.5-trader-can-register-and-log-in/1.5-story-trader-can-register-and-log-in.md) — Story, 8 pts
- [1.6 Logged-in trader sees the CryptoPulse app shell](1.6-logged-in-trader-sees-the-cryptopulse-app-shell/1.6-story-logged-in-trader-sees-the-cryptopulse-app-shell.md) — Story, 3 pts
- [1.7 Set up CI pipelines for both repos](1.7-set-up-ci-pipelines-for-both-repos/1.7-task-set-up-ci-pipelines-for-both-repos.md) — Task, 5 pts
- [1.8 Add structured logs, health checks, metrics and error tracking](1.8-add-structured-logs-health-checks-metrics-and/1.8-task-add-structured-logs-health-checks-metrics-and.md) — Task, 3 pts
- [1.9 Add a logged-in WebSocket channel for live updates](1.9-add-a-logged-in-websocket-channel-for-live-updates/1.9-task-add-a-logged-in-websocket-channel-for-live-updates.md) — Task, 3 pts

### Out of scope
- Moving to the spec's single-repo layout (team decision: keep be-ai-trader and fe-ai-trader).
- Switching the frontend to MUI (team decision: keep Bootstrap).

### How we'll measure success
- A new developer can start the API, worker and scheduler with one command (`./scripts/dev.sh`).
- CI runs lint, type checks, tests, and security checks on every pull request.
