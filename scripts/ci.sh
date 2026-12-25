#!/bin/sh
# بوابة الـCI: اللي بيتشغّل على أي PR.
# ١) نسخ shared/ و midad check لكل خدمة.
# ٢) تشغيل الخدمات الأربع محليًا على 8810-8813.
# ٣) بوابة الحالات: بتفشل لو مجموعة نزلت أو ظهر جواب غلط جديد.
# ٤) بوابين الحساب: الحذف الحقيقي، والتصدير، والاستعادة.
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
cleanup() {
  kill $pids 2>/dev/null || true
}
trap cleanup EXIT INT TERM
for s in catalog parser diary gateway; do
  ( cd "services/$s" && exec "$MIDAD" run . >"/tmp/daftar-$s.log" 2>&1 ) &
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
  echo "البوابة ما قامتش. اللوج:" >&2
  tail -n 40 /tmp/daftar-*.log >&2 || true
  exit 1
fi

echo "== بوابة الحالات"
if ! python3 tests/gate.py; then
  echo "البوابة حمرا — التفاصيل فوق." >&2
  exit 1
fi

echo "== بوابين الحساب"
python3 tests/doors.py

echo "== تمام: البوابة خضرا والبوابين شغالين."
