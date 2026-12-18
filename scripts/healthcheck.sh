#!/usr/bin/env bash

SERVICES="nginx servicedesk-api prometheus prometheus-node-exporter prometheus-alertmanager \
prometheus-postgres-exporter grafana-server alert-receiver"

rc=0

ok() {
    printf '  %-34s \e[32mOK\e[0m\n' "$1"
}

fail() {
    printf '  %-34s \e[31mFALLO\e[0m %s\n' "$1" "$2"
    rc=1
}

echo "Servicios:"

for s in $SERVICES; do
    if systemctl is-active --quiet "$s"; then
        ok "$s"
    else
        fail "$s" "$(systemctl is-active "$s")"
    fi
done

systemctl is-active --quiet servicedesk-backup.timer && ok "servicedesk-backup.timer" \
    || fail "servicedesk-backup.timer"

echo "Comprobaciones funcionales:"

pg_isready -q -h 127.0.0.1 \
    && ok "PostgreSQL acepta conexiones" \
    || fail "PostgreSQL" "pg_isready"

H=$(curl -sk -m 5 https://127.0.0.1/api/health)

[[ "$H" == *'"database":"ok"'* ]] \
    && ok "API /api/health" \
    || fail "API /api/health" "${H:-sin respuesta}"

DISK=$(df --output=pcent / | tail -n 1 | tr -dc '0-9')

[ "$DISK" -lt 85 ] \
    && ok "Disco / (${DISK} %)" \
    || fail "Disco / (${DISK} %)" "supera el 85 %"

LAST=$(ls -1t /var/backups/servicedesk/*.dump 2>/dev/null | head -n 1)

[ -n "$LAST" ] \
    && ok "Último backup: $(basename "$LAST")" \
    || fail "Backups" "no hay copias"

exit $rc
