#!/usr/bin/env bash
# Nightly backup of the app database: /var/backups/app-YYYY-MM-DD.sql.gz, keeping the last 7 days.
# Runs on the VPS from root's crontab (see "Backups and the waitlist purge" in the README):
#   0 3 * * * /path/to/repo/scripts/backup.sh >> /var/log/app-backup.log 2>&1
set -euo pipefail

# Every exit with a non-zero status writes a dated FAILED line to the log, even a silent one: when the OOM killer or a
# reboot kills pg_dump, `docker compose exec` exits 137 without a message and set -e stops the script. Failed nights
# still prune (below), so 7 of them in a row leave no backup, and this line is how the operator finds out. The trap
# also removes the temporary file of a dump that failed.
tmp=
on_exit() {
  local status=$?
  [ -z "$tmp" ] || rm -f "$tmp"
  if [ "$status" -ne 0 ]; then
    echo "$(date -u '+%F %T') UTC: backup FAILED (exit $status)" >&2
  fi
}
trap on_exit EXIT

cd "$(dirname "$0")/.."  # docker compose needs the repo's compose.yaml and .env

dir=${BACKUP_DIR:-/var/backups}  # the tests point BACKUP_DIR elsewhere
mkdir -p "$dir"

# Prune first, so it also runs on a night when the dump fails (set -e stops the script there): the privacy notice
# promises that deleted data leaves the backups within 7 days, failed nights or not.
# - Backups: GNU find's -mtime +7 would keep each one until it is 8 full days old (it rounds ages down to whole
#   days). This prune runs before tonight's dump, and last week's backup is dated when last week's dump finished, so
#   it is younger than 7 days by that dump's whole duration: the hour of slack has to cover it. This database dumps
#   in seconds; a dump that took more than an hour would leave its backup for an eighth night.
# - Temporary files: a dump killed with SIGKILL (the trap can't run) leaves its .app-backup.* file, which holds the
#   waitlist's emails. A running dump is minutes old, so a file older than a day is an orphan.
find "$dir" -maxdepth 1 -type f -name 'app-*.sql.gz' -mmin +$((7 * 24 * 60 - 60)) -delete
find "$dir" -maxdepth 1 -type f -name '.app-backup.*' -mmin +$((24 * 60)) -delete

# Dump to a temporary file and rename it only if pg_dump and gzip both succeed (pipefail): a failed dump leaves no
# file named like a good backup, and the old backups stay. mktemp makes the file readable only by its owner; the
# dump holds the waitlist's emails.
tmp=$(mktemp "$dir/.app-backup.XXXXXX")
docker compose exec -T db pg_dump -U app app | gzip > "$tmp"
out="$dir/app-$(date +%F).sql.gz"
mv "$tmp" "$out"
echo "$(date -u '+%F %T') UTC: wrote $out"
