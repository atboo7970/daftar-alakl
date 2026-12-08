#!/bin/sh
# يشغّل الخدمات الأربع محليًا على 8810-8813. المدخل: midad في الـPATH، أو MIDAD=/path/to/midad.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
MIDAD="${MIDAD:-midad}"

if ! command -v "$MIDAD" >/dev/null 2>&1; then
  echo "مش لاقي midad. نزّله من github.com/midadlang/midad أو حدّد المسار: MIDAD=/tmp/midad/midad $0" >&2
  exit 1
fi

pids=""
for s in catalog parser diary gateway; do
  ( cd "$ROOT/services/$s" && exec "$MIDAD" run . ) &
  pids="$pids $!"
done
trap 'kill $pids 2>/dev/null' EXIT INT TERM

i=0
while [ "$i" -lt 60 ]; do
  if curl -fsS -o /dev/null "http://127.0.0.1:8810/health" 2>/dev/null; then
    echo "شغال على http://127.0.0.1:8810"
    wait $pids
    exit 0
  fi
  i=$((i + 1))
  sleep 0.5
done

echo "البوابة ما قامتش. شوف اللوج فوق." >&2
exit 1
