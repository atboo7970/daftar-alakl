#!/usr/bin/env python3
"""مقياس دقة المحلّل: بياخد tests/cases.json ويروح لخدمة المحلّل (8812).

بعدّ ثلاث حاجات لكل جملة:
- الأكلات: كل أكلة متوقعة موجودة بالاسم، ومفيش أكلة زيادة.
- الكمية: الحصص زي المتوقع (فرق 0.01).
- الوجبة: فطار/غدا/عشا/سناك صح.
والنية واليوم لو الحالة بتحددهم.
"""
import json
import sys
import urllib.request

CASES = sys.argv[1] if len(sys.argv) > 1 else "tests/cases/cases.json"
URL = "http://127.0.0.1:8812/parse"


def norm(s):
    s = str(s)
    for a, b in [("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه")]:
        s = s.replace(a, b)
    return s.strip()


def post(payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(URL, data=data, headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def check(case, got):
    fails = []
    exp_items = case["items"]
    got_items = got.get("items", [])
    used = set()
    for e in exp_items:
        hit = None
        for i, g in enumerate(got_items):
            if i in used:
                continue
            if norm(e["name"]) in norm(g["name"]) or norm(g["name"]) in norm(e["name"]):
                hit = (i, g)
                break
        if not hit:
            fails.append("مفقود: %s" % e["name"])
            continue
        used.add(hit[0])
        if abs(float(hit[1]["portions"]) - float(e["portions"])) > 0.011:
            fails.append("كمية %s: متوقع %s جاي %s" % (e["name"], e["portions"], hit[1]["portions"]))
    for i, g in enumerate(got_items):
        if i not in used:
            fails.append("زيادة: %s" % g["name"])
    if case.get("intent") and got.get("intent") != case["intent"]:
        fails.append("نية: متوقع %s جاي %s" % (case["intent"], got.get("intent")))
    if case.get("meal") and got.get("meal") != case["meal"]:
        fails.append("وجبة: متوقع %s جاي %s" % (case["meal"], got.get("meal")))
    if case.get("day") and got.get("day") != case["day"]:
        fails.append("يوم: متوقع %s جاي %s" % (case["day"], got.get("day")))
    return fails


def main():
    spec = json.load(open(CASES, encoding="utf-8"))
    today = spec["today"]
    total = 0
    items_ok = 0
    qty_ok = 0
    meal_ok = 0
    all_ok = 0
    misses = []
    for case in spec["cases"]:
        total += 1
        got = post({"text": case["text"], "today": today, "hour": case["hour"]})
        fails = check(case, got)
        item_fail = [f for f in fails if f.startswith(("مفقود", "زيادة"))]
        qty_fail = [f for f in fails if f.startswith("كمية")]
        meal_fail = [f for f in fails if f.startswith("وجبة")]
        if not item_fail:
            items_ok += 1
        if not qty_fail:
            qty_ok += 1
        if not meal_fail:
            meal_ok += 1
        if not fails:
            all_ok += 1
        else:
            misses.append((case["id"], case["text"], fails, [g["name"] + " " + str(g["portions"]) for g in got.get("items", [])]))
    print("جمل: %d" % total)
    print("الأكلات صح: %d/%d (%.1f%%)" % (items_ok, total, 100.0 * items_ok / total))
    print("الكمية صح: %d/%d (%.1f%%)" % (qty_ok, total, 100.0 * qty_ok / total))
    print("الوجبة صح: %d/%d (%.1f%%)" % (meal_ok, total, 100.0 * meal_ok / total))
    print("الجملة كاملة صح: %d/%d (%.1f%%)" % (all_ok, total, 100.0 * all_ok / total))
    print("")
    print("اللي غلط:")
    for cid, text, fails, got in misses:
        print("  #%s %s" % (cid, text))
        for f in fails:
            print("      - %s" % f)
        print("      جه: %s" % ", ".join(got))
    json.dump({"total": total, "items": items_ok, "qty": qty_ok, "meal": meal_ok, "all": all_ok,
               "misses": [{"id": m[0], "text": m[1], "fails": m[2], "got": m[3]} for m in misses]},
              open(sys.argv[2] if len(sys.argv) > 2 else "tests/result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
