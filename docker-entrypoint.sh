#!/bin/sh
# Start the four midad services, wait until the gateway answers, then put the
# gateway on $PORT (the host gives us one port, the services use fixed local ones).
set -eu

PORT="${PORT:-8080}"
APP="${APP_DIR:-/app}"

# عين على كل طلب: الـruntime بيكتب سطر لكل طلب (الحالة والمدّة). شغّال افتراضيًا
# لأن ٥٠٠ من غير أي أثر هو اللي خلّى عيب ياخد يومين يتشاف (ديسمبر).
# التكلفة: سطر لكل طلب في اللوج (حجم لوج على Railway + كتابة). بيتشال لما مداد
# تخلي المعالج نفسه يقرا الـrequest id ويطبعه، أو لما يبقى عندنا لوج منظم بدله.
export MIDAD_REQUEST_LOG="${MIDAD_REQUEST_LOG:-1}"

# The diary database lives on the host's persistent disk, and that disk is
# mounted at /app/diary/data (the path the service had before it moved under
# services/). Keep writing to the same file: point the service's data/ at the
# mount. With no mount there is no /app/diary/data, and a local run keeps its
# own services/diary/data directory.
if [ -d "$APP/diary/data" ]; then
  rm -rf "$APP/services/diary/data"
  ln -sfn "$APP/diary/data" "$APP/services/diary/data"
  echo "diary data: $APP/services/diary/data -> $(readlink "$APP/services/diary/data")"
fi

# سطر الإقلاع: الفلاج اللي بيمنع ٥٠٠ على كل نداء محلي لازم يبان في اللوج،
# مش في الملف بس. لو الرقم ده مش في لوج النشر، الفلاج ما اتطبّقش.
echo "boot: $(midad --version) | run flags: --no-native-handlers | cc: $(command -v cc || echo none) | MIDAD_REQUEST_LOG: ${MIDAD_REQUEST_LOG:-off} | port: ${PORT} | app: ${APP}"

for s in catalog parser diary gateway; do
  ( cd "$APP/services/$s" && midad run --no-native-handlers . >> "/tmp/$s.log" 2>&1 ) &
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
  echo "gateway did not come up" >&2
  tail -n 40 /tmp/*.log >&2 || true
  exit 1
fi

exec socat "TCP-LISTEN:${PORT},fork,reuseaddr" TCP:127.0.0.1:8810
