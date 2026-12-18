#!/usr/bin/env bash
URL="${1:-https://127.0.0.1/api/incidents}"
OUT="$HOME/carga_$(date +%Y%m%d_%H%M).txt"
for c in 1 5 10 25 50 100 200; do
  echo "=== Concurrencia $c · inicio $(date +%T)" | tee -a "$OUT"
  hey -z 60s -c "$c" "$URL" \
    | grep -E 'Requests/sec|Average|Slowest|50% in|95% in|99% in|\[[0-9]+\]' | tee -a "$OUT"
  echo "=== fin $(date +%T)" | tee -a "$OUT"
  sleep 30
done
