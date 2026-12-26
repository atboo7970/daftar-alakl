#!/bin/sh
# قياس المحلّل تحت طلبات متوازية على آلة الـrunner، بإعدادين: الافتراضي و MIDAD_WORKERS=4.
# سطر لكل n، ولوج الخدمات كامل في الآخر (مفيش tail).
set -u

ROOT=$(cd "$(dirname "$0")/.." && pwd)
MIDAD="${MIDAD:-midad}"
cd "$ROOT"

echo "== الآلة"
nproc
free -m | head -2
"$MIDAD" --version

stop_all() {
  for port in 8810 8811 8812 8813; do
    pid=$(ss -ltnp 2>/dev/null | grep ":$port " | grep -o 'pid=[0-9]*' | cut -d= -f2 | head -1)
    if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || true; fi
  done
  sleep 1
}

run_config() {
  label="$1"
  workers="$2"
  echo "== إعداد: $label (MIDAD_WORKERS=$workers)"
  stop_all
  for s in catalog parser diary gateway; do
    ( cd "services/$s" && MIDAD_WORKERS="$workers" exec "$MIDAD" run . >"/tmp/probe-$label-$s.log" 2>&1 ) &
  done
  i=0
  while [ "$i" -lt 60 ]; do
    if curl -fsS -o /dev/null "http://127.0.0.1:8810/health" 2>/dev/null; then
      break
    fi
    i=$((i + 1))
    sleep 0.5
  done
  PROBE_LABEL="$label" python3 scripts/probe500.py
}

run_config default 1
run_config workers4 4
stop_all

for s in parser catalog; do
  echo "===== لوج $s (إعداد workers4) ($(wc -l < "/tmp/probe-workers4-$s.log") سطر) ====="
  cat "/tmp/probe-workers4-$s.log"
done
