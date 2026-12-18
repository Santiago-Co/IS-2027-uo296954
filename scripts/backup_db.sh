#!/usr/bin/env bash
set -euo pipefail
DB=servicedesk
DIR=/var/backups/servicedesk
KEEP=7
PROM=/var/lib/prometheus/node-exporter    
FILE="$DIR/${DB}_$(date +%Y%m%d_%H%M%S).dump"
trap 'echo "$(date -Is) BACKUP FALLIDO" >&2; rm -f "$FILE"' ERR
install -d -m 700 "$DIR"
runuser -u postgres -- pg_dump -Fc "$DB" > "$FILE"
pg_restore --list "$FILE" > /dev/null                    
sha256sum "$FILE" > "$FILE.sha256"                       

ls -1t "$DIR"/${DB}_*.dump | tail -n +$((KEEP + 1)) | while read -r old; do
  rm -f -- "$old" "$old.sha256"
done

if [ -d "$PROM" ]; then
  printf 'servicedesk_backup_last_success_timestamp_seconds %s\nservicedesk_backup_size_bytes %s\n' \
    "$(date +%s)" "$(stat -c %s "$FILE")" > "$PROM/servicedesk_backup.prom.tmp"
  mv "$PROM/servicedesk_backup.prom.tmp" "$PROM/servicedesk_backup.prom"
fi
echo "$(date -Is) Backup OK: $FILE ($(du -h "$FILE" | cut -f1))"
