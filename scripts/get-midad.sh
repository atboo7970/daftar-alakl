#!/bin/sh
# ينزّل باينري مداد اللي التطبيق متبني عليه، ويتحقق من الرقم والـsha والحجم
# اللي في midad-version.env (نفس اللي الـDockerfile بيستخدمه).
#
# الاستخدام:  scripts/get-midad.sh [وجهة]      (الافتراضي /tmp/midad/midad)
#            MIDAD=/tmp/midad/midad scripts/run-local.sh
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
DEST=${1:-/tmp/midad/midad}
. "$ROOT/midad-version.env"

mkdir -p "$(dirname "$DEST")"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "بنزّل مداد $MIDAD_VERSION…"
curl -fsSL -o "$TMP/midad.tar.gz" "$MIDAD_URL"
curl -fsSL -o "$TMP/midad.tar.gz.sha256" "$MIDAD_URL.sha256"

# الرقم اللي عندنا لازم يطابق اللي الفريق نشره، وبعدين الملف نفسه يتفحص.
grep -q "$MIDAD_SHA256" "$TMP/midad.tar.gz.sha256" || {
  echo "الـsha المنشور مش مطابق للرقم المثبّت في midad-version.env" >&2
  exit 1
}
( cd "$TMP" && sed "s#midad-x86_64-unknown-linux-gnu.tar.gz#midad.tar.gz#" midad.tar.gz.sha256 | sha256sum -c - )
[ "$(wc -c < "$TMP/midad.tar.gz")" = "$MIDAD_BYTES" ] || {
  echo "حجم الملف مش $MIDAD_BYTES بايت" >&2
  exit 1
}

tar xzf "$TMP/midad.tar.gz" -C "$TMP"
echo "$MIDAD_BIN_SHA256  $TMP/midad" | sha256sum -c -
install -m 0755 "$TMP/midad" "$DEST"
test "$("$DEST" --version)" = "midad $MIDAD_VERSION"
echo "تمام: $DEST ($("$DEST" --version))"
