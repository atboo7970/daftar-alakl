#!/bin/sh
# يفحص التنظيم والأنواع، بيشغّل الخدمات محليًا، ويجري مجموعات التقييم الخمس.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
MIDAD="${MIDAD:-midad}"
cd "$ROOT"

echo "== نسخ shared/"
python3 scripts/shared.py check

echo "== midad check"
for s in catalog parser diary gateway; do
  printf '%s: ' "$s"
  ( cd "services/$s" && "$MIDAD" check . )
done

echo "== الخدمات"
pids=""
for s in catalog parser diary gateway; do
  ( cd "services/$s" && exec "$MIDAD" run . >/tmp/daftar-$s.log 2>&1 ) &
  pids="$pids $!"
done
trap 'kill $pids 2>/dev/null' EXIT INT TERM

i=0
while [ "$i" -lt 60 ]; do
  curl -fsS -o /dev/null "http://127.0.0.1:8810/health" 2>/dev/null && break
  i=$((i + 1))
  sleep 0.5
done

echo "== التقييم"
python3 tests/run.py tests/cases/cases.json
python3 tests/run.py tests/cases/holdout.json
python3 tests/run.py tests/cases/blind.json
python3 tests/multi.py tests/cases/multi-unseen.json
python3 tests/multi.py tests/cases/multi-tuned.json
