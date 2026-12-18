#!/usr/bin/env bash
set -euo pipefail
DIR=/var/backups/servicedesk
FILE="${1:-$(ls -1t "$DIR"/servicedesk_*.dump | head -n 1)}"
T0=$(date +%s)
trap 'echo "RESTAURACIÓN FALLIDA: revisa el error; la API sigue parada" >&2' ERR
echo "[$(date +%T)] Restaurando desde $FILE"
sha256sum -c "$FILE.sha256"
systemctl stop servicedesk-api                              
runuser -u postgres -- dropdb --if-exists --force servicedesk
runuser -u postgres -- createdb servicedesk
runuser -u postgres -- pg_restore --exit-on-error -d servicedesk < "$FILE"
systemctl start servicedesk-api
sleep 3
curl -sk https://127.0.0.1/api/health; echo
echo "[$(date +%T)] Restauración completada en $(( $(date +%s) - T0 )) s"
