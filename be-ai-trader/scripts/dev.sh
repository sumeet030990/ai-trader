#!/usr/bin/env bash
# Start the API, the Celery worker and the Celery scheduler (beat) together.
# Needs Postgres and Redis to be running already. Press Ctrl+C to stop all three.
set -euo pipefail
cd "$(dirname "$0")/.."

pids=()
stop_all() {
  trap - EXIT
  trap '' INT TERM # a second signal must not cut the clean-up short
  kill "${pids[@]}" 2>/dev/null || true
  wait || true
}
trap stop_all EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

uv run fastapi dev &
pids+=($!)
uv run celery -A app.worker.celery_app worker &
pids+=($!)
uv run celery -A app.worker.celery_app beat &
pids+=($!)

# If any one of them stops, stop the others too, so a crash is not missed.
while true; do
  for pid in "${pids[@]}"; do
    if ! kill -0 "$pid" 2>/dev/null; then
      echo "A process stopped. Stopping the others." >&2
      exit 1
    fi
  done
  sleep 1
done
