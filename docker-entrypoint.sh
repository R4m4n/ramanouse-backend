#!/usr/bin/env bash
set -e

DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-3306}"

if [ -n "${DB_HOST}" ] && [ "${SKIP_DB_WAIT:-0}" != "1" ]; then
  echo "Waiting for MySQL at ${DB_HOST}:${DB_PORT} ..."
  until mysqladmin ping -h "${DB_HOST}" -P "${DB_PORT}" --silent 2>/dev/null; do
    sleep 2
  done
fi

if [ "$#" -gt 0 ]; then
  exec "$@"
fi

if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
  flask --app app db upgrade
  python seeder/seed_all.py
fi

exec gunicorn app:app \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-4}" \
  --timeout 60 \
  --access-logfile - \
  --error-logfile -
