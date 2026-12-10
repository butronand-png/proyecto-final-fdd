#!/usr/bin/env bash
# Nightly backup of the app database: /var/backups/app-YYYY-MM-DD.sql.gz, keeping the last 7 days.
# Runs on the VPS from root's crontab (see "Backups and the waitlist purge" in the README):
#   0 3 * * * /path/to/repo/scripts/backup.sh >> /var/log/app-backup.log 2>&1
set -euo pipefail
cd "$(dirname "$0")/.."  # docker compose needs the repo's compose.yaml and .env

dir=${BACKUP_DIR:-/var/backups}  # the tests point BACKUP_DIR elsewhere
mkdir -p "$dir"

# Dump to a temporary file and rename it only if pg_dump and gzip both succeed (pipefail): a failed dump leaves no
# file named like a good backup, and the old backups stay. mktemp makes the file readable only by its owner; the
# dump holds the waitlist's emails.
tmp=$(mktemp "$dir/.app-backup.XXXXXX")
trap 'rm -f "$tmp"' EXIT
docker compose exec -T db pg_dump -U app app | gzip > "$tmp"
out="$dir/app-$(date +%F).sql.gz"
mv "$tmp" "$out"

# Delete the backups older than 7 days: the privacy notice promises that deleted data leaves the backups within 7
# days. GNU find's -mtime +7 would keep each one until it is 8 full days old (it rounds ages down to whole days). The
# hour of slack deletes last week's backup even if it finished a few seconds later in the day than this one.
find "$dir" -name 'app-*.sql.gz' -mmin +$((7 * 24 * 60 - 60)) -delete
echo "$(date -u '+%F %T') UTC: wrote $out"
