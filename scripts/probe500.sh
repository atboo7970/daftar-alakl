#!/bin/sh
# قياس: المحلّل تحت طلبات متوازية، على آلة الـrunner. بيفشل البناء لو الخدمات ما قامتش.
# اللوج الكامل للمحلّل والجدول بيتطبع في الآخر — مفيش tail، عشان بداية الخطأ متتقصّش.
set -u

ROOT=$(cd "$(dirname "$0")/.." && pwd)
MIDAD="${MIDAD:-midad}"
cd "$ROOT"

echo "== الآلة"
nproc
free -m | head -2
"$MIDAD" --version

echo "== الخدمات"
pids=""
cleanup() {
  kill $pids 2>/dev/null || true
}
trap cleanup EXIT INT TERM
for s in catalog parser diary gateway; do
  ( cd "services/$s" && exec "$MIDAD" run . >"/tmp/probe-$s.log" 2>&1 ) &
  pids="$pids $!"
done

i=0
while [ "$i" -lt 60 ]; do
  if curl -fsS -o /dev/null "http://127.0.0.1:8810/health" 2>/dev/null; then
    break
  fi
  i=$((i + 1))
  sleep 0.5
done
if ! curl -fsS -o /dev/null "http://127.0.0.1:8810/health" 2>/dev/null; then
  echo "الخدمات ما قامتش" >&2
  exit 1
fi

echo "== السّلّم"
python3 scripts/probe500.py

for s in parser catalog gateway diary; do
  echo "===== لوج $s ($(wc -l < "/tmp/probe-$s.log") سطر) ====="
  cat "/tmp/probe-$s.log"
done
