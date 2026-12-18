#!/usr/bin/env bash
set -euo pipefail
FILE=$(ls -1t /var/backups/servicedesk/servicedesk_*.dump | head -n 1)
sha256sum -c "$FILE.sha256"
runuser -u postgres -- dropdb --if-exists servicedesk_verify
runuser -u postgres -- createdb servicedesk_verify
runuser -u postgres -- pg_restore --exit-on-error -d servicedesk_verify < "$FILE"
N=$(runuser -u postgres -- psql -d servicedesk_verify -tAc "SELECT count(*) FROM incidents")
runuser -u postgres -- dropdb servicedesk_verify
echo "Copia verificada: $FILE contiene $N incidencias"
