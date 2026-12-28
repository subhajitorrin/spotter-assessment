#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cleanup() {
  echo ""
  echo "Stopping backend and frontend..."
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
  wait "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
  exit 0
}

trap cleanup INT TERM

echo "Starting Django backend on http://127.0.0.1:8000 ..."
cd "$ROOT_DIR/backend"
./venv/bin/python manage.py runserver 127.0.0.1:8000 &
BACKEND_PID=$!

echo "Starting React frontend on http://localhost:5173 ..."
cd "$ROOT_DIR/frontend"
bun dev &
FRONTEND_PID=$!

echo "Both servers are running. Press Ctrl+C to stop."
wait
