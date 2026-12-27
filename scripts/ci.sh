#!/bin/sh
# فخ: `midad check` بيطلع ok على دالة محدش بينادي عليها — اللي بيتفحص هو اللي متوصل بـroute بس (http_request عدّى في دالة مش مستخدمة، وطلع unknown function لما دخل route).
# بوابة الـCI: اللي بيتشغّل على أي PR.
# ١) نسخ shared/ و midad check لكل خدمة.
# ٢) تشغيل الخدمات الأربع محليًا على 8810-8813.
# ٣) بوابة الحالات: بتفشل لو مجموعة نزلت أو ظهر جواب غلط جديد.
# ٤) بوابين الحساب: الحذف الحقيقي، والتصفير، والتصدير، والاستعادة.
# ٥) حالات الرد: كوكي بايظ ⇒ ٤٠١ على كل روت، والدفتر الواقع ⇒ ٥٠٣.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
MIDAD="${MIDAD:-midad}"
# عين على كل طلب: الـruntime بيكتب سطر لكل طلب (الحالة والمدّة) لما المتغيّر ده يكون شغال.
MIDAD_REQUEST_LOG=1
export MIDAD_REQUEST_LOG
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
catalog_pid=""
diary_pid=""
cleanup() {
  kill $pids 2>/dev/null || true
}
trap cleanup EXIT INT TERM
for s in catalog parser diary gateway; do
  ( cd "services/$s" && exec "$MIDAD" run --no-native-handlers . >"/tmp/daftar-$s.log" 2>&1 ) &
  pids="$pids $!"
  if [ "$s" = "catalog" ]; then
    catalog_pid=$!
  fi
  if [ "$s" = "diary" ]; then
    diary_pid=$!
  fi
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

# حالات الرد: كل روت بيعمل مع الدفتر بيتقاس مرتين — كوكي بايظ وهو شغال (٤٠١)،
# وجلسة صحيحة وهو واقع (٥٠٣). العيب كان في http_post اللي بيبلع الحالة.
status_red=0
echo "== حالات الرد (كوكي بايظ ⇒ ٤٠١)"
if ! PHASE=cookie python3 tests/doors.py; then
  echo "الكوكي البايظ مش بيرد ٤٠١ على كل الروتات." >&2
  status_red=1
fi

echo "== حالات الرد (الدفتر واقع ⇒ ٥٠٣)"
if [ -n "$diary_pid" ]; then
  kill "$diary_pid" 2>/dev/null || true
fi
i=0
while [ "$i" -lt 20 ]; do
  if ! curl -s -o /dev/null --max-time 1 "http://127.0.0.1:8813/health" 2>/dev/null; then
    break
  fi
  i=$((i + 1))
  sleep 0.2
done
if ! PHASE=down python3 tests/doors.py; then
  echo "الدفتر الواقع مش بيرد ٥٠٣ على كل الروتات." >&2
  status_red=1
fi
( cd "services/diary" && exec "$MIDAD" run --no-native-handlers . >>"/tmp/daftar-diary.log" 2>&1 ) &
pids="$pids $!"
i=0
while [ "$i" -lt 40 ]; do
  if curl -fsS -o /dev/null "http://127.0.0.1:8813/health" 2>/dev/null; then
    break
  fi
  i=$((i + 1))
  sleep 0.5
done

# الحارس: ٥٠٠ بالعافية (سيرفر بطيء مكان الجدول) ولازم يبان في اللوج بسببه.
# بنقفل الجدول هنا، فده آخر حاجة بتتجرّب.
echo "== حارس اللوج (٥٠٠ لازم يبان بسببه)"
if [ -n "$catalog_pid" ]; then
  kill "$catalog_pid" 2>/dev/null || true
fi
i=0
while [ "$i" -lt 20 ]; do
  if ! curl -s -o /dev/null --max-time 1 "http://127.0.0.1:8811/health" 2>/dev/null; then
    break
  fi
  i=$((i + 1))
  sleep 0.2
done
guard=0
if ! python3 tests/fivehundred.py; then
  echo "حارس اللوج أحمر: ٥xx بيعدّي من غير سطر في اللوج بيقول سببه." >&2
  guard=1
fi

# نرجّع الجدول مكانه مهما كانت نتيجة الحارس، عشان أي حاجة بعدنا تلاقي منظومة كاملة.
( cd "services/catalog" && exec "$MIDAD" run --no-native-handlers . >>"/tmp/daftar-catalog.log" 2>&1 ) &
pids="$pids $!"
i=0
while [ "$i" -lt 40 ]; do
  if curl -fsS -o /dev/null "http://127.0.0.1:8811/health" 2>/dev/null; then
    break
  fi
  i=$((i + 1))
  sleep 0.5
done

if [ "$guard" = "1" ]; then
  exit 1
fi

if [ "$status_red" = "1" ]; then
  exit 1
fi

echo "== تمام: البوابة خضرا والبوابين شغالين، وحالات الرد صح."
