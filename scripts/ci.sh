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

# الخدمة بتقوم على /health قبل ما الجدول يبقى جاهز، وأول طلب على الآلة البطيئة
# بيرجع ٥٠٠. بنسخّن بطلب حقيقي بدل ما البوابة تفشل على السباق ده.
echo "== تسخين"
i=0
while [ "$i" -lt 40 ]; do
  pcode=$(curl -s -o /dev/null -w '%{http_code}' -X POST "http://127.0.0.1:8812/parse" -H 'content-type: application/json' -d '{"text":"اكلت بيضة","today":"2026-12-09","hour":13}' || true)
  ccode=$(curl -s -o /dev/null -w '%{http_code}' -X POST "http://127.0.0.1:8811/item" -H 'content-type: application/json' -d '{"name":"بيض مقلي"}' || true)
  if [ "$pcode" = "200" ] && [ "$ccode" = "200" ]; then
    echo "دافي (محاولة $i)"
    break
  fi
  i=$((i + 1))
  sleep 1
done

echo "== بوابة الحالات"
if ! python3 tests/gate.py; then
  echo "البوابة حمرا — التفاصيل فوق." >&2
  exit 1
fi

echo "== بوابين الحساب"
python3 tests/doors.py

echo "== تمام: البوابة خضرا والبوابين شغالين."
