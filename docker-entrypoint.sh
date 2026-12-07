#!/bin/sh
# Start the four midad services, wait until the gateway answers, then put the
# gateway on $PORT (the host gives us one port, the services use fixed local ones).
set -eu

PORT="${PORT:-8080}"

for s in catalog parser diary gateway; do
  ( cd "${APP_DIR:-/app}/$s" && midad run . >> "/tmp/$s.log" 2>&1 ) &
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
