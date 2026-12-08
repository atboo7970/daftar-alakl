#!/usr/bin/env python3
"""مقياس «اللي مش في الجدول»: كل جملة لازم تطلع سطر مسجّل، مش رفض.

بيتحقق من أربع حاجات لكل جملة:
- النية «add» مش «unknown».
- فيه صنف واحد على الأقل، واسمه مش فاضي.
- السعرات والجرامات في مدى معقول (مش صفر ومش رقم من الهوا).

وبيطبع كمان كام صنف اتعلم إنه تقدير (`estimated`) — ده اللي بيوري المسار الجديد
شغال، مش شرط للنجاح لو الجدول عرف الأكلة.

الاستخدام: python3 tests/unknown_run.py [cases.json] [base_url]
"""
import json
import sys
import urllib.request

CASES = sys.argv[1] if len(sys.argv) > 1 else "tests/cases/unknown.json"
URL = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8812") + "/parse"

KCAL_MIN, KCAL_MAX = 50, 900
GRAM_MIN, GRAM_MAX = 10, 1200


def post(payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(URL, data=data, headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def check(case, got):
    fails = []
    items = got.get("items") or []
    if got.get("intent") != "add":
        fails.append("نية %s" % got.get("intent"))
    if not items:
        fails.append("مفيش سطر")
    for it in items:
        name = str(it.get("name") or "").strip()
        kcal = float(it.get("kcal") or 0)
        grams = float(it.get("grams") or 0)
        if not name:
            fails.append("اسم فاضي")
        if not (KCAL_MIN <= kcal <= KCAL_MAX):
            fails.append("سعرات %s" % kcal)
        if not (GRAM_MIN <= grams <= GRAM_MAX):
            fails.append("جرامات %s" % grams)
    return fails


def main():
    cases = json.load(open(CASES, encoding="utf-8"))
    ok = 0
    estimated = 0
    for c in cases:
        try:
            got = post({"text": c["text"], "today": "2026-12-09", "hour": 21})
        except Exception as e:  # noqa: BLE001
            print("✗ %s — الطلب فشل: %s" % (c["text"], e))
            continue
        fails = check(c, got)
        items = got.get("items") or []
        line = ", ".join(
            "%s %s×%s = %s جم / %s" % (i.get("name"), i.get("portions"), i.get("unit"), i.get("grams"), i.get("kcal"))
            for i in items
        ) or "—"
        if fails:
            print("✗ %s — %s | %s" % (c["text"], line, "، ".join(fails)))
        else:
            ok += 1
            mark = " (تقدير)" if any(i.get("estimated") for i in items) else ""
            print("✓ %s — %s%s" % (c["text"], line, mark))
        if any(i.get("estimated") for i in items):
            estimated += 1
    print("\nاتسجلوا %d/%d، منهم %d بتقدير معلن" % (ok, len(cases), estimated))
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
