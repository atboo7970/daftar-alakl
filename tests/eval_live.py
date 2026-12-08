#!/usr/bin/env python3
"""Language evaluation against a running deployment.

usage: python3 eval_live.py BASE cases.json out.json
Reports item accuracy, portion accuracy, and the worst failures.

تعريف «الكمية صح»: |جرامات التطبيق - جرامات المتوقع| <= 5 جرام.
تسامح مطلق واحد، مفيش نسبة ومفيش أرضية تانية.
"""
import json
import re
import sys
import time
import urllib.request
import http.cookiejar

BASE = sys.argv[1]
CASES = sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/eval-live.json"

AR_NUM = {"نص": 0.5, "نصف": 0.5, "ربع": 0.25, "واحد": 1, "اتنين": 2, "تنين": 2,
          "تلات": 3, "تلاته": 3, "ثلاث": 3, "ثلاثه": 3, "اربع": 4, "اربعه": 4,
          "خمس": 5, "خمسه": 5, "ست": 6, "سته": 6, "سبع": 7, "سبعه": 7,
          "تمان": 8, "تمانيه": 8, "تسع": 9, "تسعه": 9, "عشر": 10, "عشره": 10,
          "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "half": 0.5}
WEIGHT = {"كيلو": 1000.0, "kilo": 1000.0, "kilos": 1000.0, "kilogram": 1000.0,
          "جرام": 1.0, "gram": 1.0, "grams": 1.0}
COUNT = ["طبق", "طبقين", "صحن", "كوب", "كوبايه", "كوباية", "بيضة", "بيضتين",
         "plate", "plates", "cup", "cups", "piece", "pieces", "loaf", "spoon",
         "spoons", "sandwich", "شوية", "حبة", "حبات"]

jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def post(path, body):
    req = urllib.request.Request(BASE + path,
                                 data=json.dumps(body, ensure_ascii=False).encode(),
                                 headers={"Content-Type": "application/json"})
    with op.open(req, timeout=40) as r:
        return json.loads(r.read().decode())


def register(t):
    ar = any('\u0600' <= ch <= '\u06ff' for ch in t)
    la = any('a' <= ch.lower() <= 'z' for ch in t)
    if ar and la:
        return "mixed"
    if la:
        return "english"
    return "arabic"


def rule_grams(text, portion):
    toks = re.split(r"\s+", text)
    qty = None
    for tok in toks:
        w = tok.strip("«»،,.؟?!:")
        if w in AR_NUM:
            qty = AR_NUM[w]
            break
        if re.fullmatch(r"[0-9٠-٩]+", w):
            qty = float(w.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
            break
    if qty is None:
        qty = 1.0
    for tok in toks:
        w = tok.strip("«»،,.؟?!:")
        if w in WEIGHT:
            return qty * WEIGHT[w]
    for tok in toks:
        w = tok.strip("«»،,.؟?!:")
        if w in COUNT:
            if w == "شوية":
                return 75.0
            return qty * portion
    return 1.0 * portion


user = "eval%d" % int(time.time())
print("account:", post("/api/register", {"username": user, "password": "eval12345",
                                        "goal": 2000, "mode": ""}))
print("login:", post("/api/login", {"username": user, "password": "eval12345"}))

cases = json.load(open(CASES, encoding="utf-8"))
rows = []
t0 = time.time()
for c in cases:
    d = post("/api/chat", {"text": c["text"]})
    got = d.get("items") or []
    got_names = [i.get("name") for i in got]
    exp_names = [i["name"] for i in c["items"]]
    items_ok = sorted(got_names) == sorted(exp_names)
    qty_ok = items_ok
    if items_ok:
        by = {i.get("name"): i for i in got}
        for e in c["items"]:
            g = by[e["name"]].get("grams") or 0
            if abs(g - e["grams"]) > 5:
                qty_ok = False
    rows.append({"text": c["text"], "reg": register(c["text"]), "items_ok": items_ok,
                 "qty_ok": qty_ok, "got": got_names, "exp": exp_names,
                 "got_kcal": sum(i.get("kcal") or 0 for i in got),
                 "asks": [a.get("word") for a in (d.get("asks") or [])],
                 "confs": [[i.get("name"), i.get("conf")] for i in got],
                 "intent": d.get("intent")})

n = len(rows)
elapsed = round(time.time() - t0, 1)


def pct(k):
    return round(100.0 * sum(1 for r in rows if r[k]) / n, 1)


print("cases", n, "in", elapsed, "s")
print("items", sum(1 for r in rows if r["items_ok"]), pct("items_ok"))
print("portion", sum(1 for r in rows if r["qty_ok"]), pct("qty_ok"))
regs = {}
for r in rows:
    regs.setdefault(r["reg"], []).append(r)
for k, v in regs.items():
    print(k, len(v), "items", sum(1 for r in v if r["items_ok"]),
          round(100.0 * sum(1 for r in v if r["items_ok"]) / len(v), 1),
          "portion", sum(1 for r in v if r["qty_ok"]))
guessed=[r for r in rows if any((c[1] is not None and c[1] < 75) for c in r["confs"])]
print("guess-band sentences", len(guessed), "of", n)
print("--- worst")
bad = [r for r in rows if not (r["items_ok"] and r["qty_ok"])]
for r in bad[:20]:
    print(" |", r["text"], "| got", r["got"], "| exp", r["exp"],
          "| items", r["items_ok"], "qty", r["qty_ok"], "| asks", r["asks"])
json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT)
