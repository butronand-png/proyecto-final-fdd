#!/usr/bin/env bash
# Deletes the waitlist entries whose consent is more than 12 months old, as the privacy notice promises.
# Runs on the VPS every night from root's crontab, before the backup (see "Backups and the waitlist purge" in the
# README):
#   30 2 * * * /path/to/repo/scripts/purge_waitlist.sh >> /var/log/app-purge.log 2>&1
set -euo pipefail

# Every exit with a non-zero status writes a dated FAILED line to the log, even a silent one (psql or docker killed
# without a message, exit 137).
on_exit() {
  local status=$?
  if [ "$status" -ne 0 ]; then
    echo "$(date -u '+%F %T') UTC: purge FAILED (exit $status)" >&2
  fi
}
trap on_exit EXIT

cd "$(dirname "$0")/.."  # docker compose needs the repo's compose.yaml and .env

# psql prints the command tag, "DELETE <rows>". With ON_ERROR_STOP it exits non-zero if the statement fails, and
# set -e stops the script before it reports anything.
tag=$(docker compose exec -T db psql -U app app -v ON_ERROR_STOP=1 \
  -c "DELETE FROM waitlist WHERE consent_at < now() - interval '12 months'")
echo "$(date -u '+%F %T') UTC: deleted ${tag#DELETE } waitlist entries with consent older than 12 months"
