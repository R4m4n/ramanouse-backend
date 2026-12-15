#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "1. Starting MySQL and building backend API + worker..."
docker compose up -d --build db api worker

echo "2. Waiting for API /healthz..."
until curl -sf http://127.0.0.1:8000/healthz >/dev/null; do
  sleep 2
done
echo "API is healthy."

echo "3. Backend deployment complete (db, api, worker). Deploy/start ramanouse-frontend separately against http://127.0.0.1:8000 or https://api.ramanouse.com."
