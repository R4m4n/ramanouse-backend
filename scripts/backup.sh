#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/var/backups/ramanouse}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "${BACKUP_DIR}"

# Database dump
docker exec ramanouse_db mysqldump \
  -u "${MYSQL_USER:-ramanouse}" \
  -p"${MYSQL_PASSWORD:-ramanouse}" \
  --single-transaction --routines --triggers \
  ramanouse | gzip > "${BACKUP_DIR}/db-${STAMP}.sql.gz"

# Uploads archive
tar -czf "${BACKUP_DIR}/uploads-${STAMP}.tar.gz" -C /var/lib/docker/volumes/ramanouse-backend_uploads-private _data

# Prune backups older than 14 days
find "${BACKUP_DIR}" -type f -mtime +"${RETENTION_DAYS}" -delete
echo "Backup saved: ${BACKUP_DIR}/db-${STAMP}.sql.gz"
