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

echo "3. Building and starting Next.js frontend (with live API reachable for SSG)..."
docker compose up -d --build web

echo "4. Deployment complete."
