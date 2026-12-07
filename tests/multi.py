import json, sys, urllib.request

P = "http://127.0.0.1:8812/parse"
C = "http://127.0.0.1:8811/item"

def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))

def catalog_row(name):
    try:
        d = post(C, {"name": name})
        return d
    except Exception:
        return None

def register(t):
    ar = any('\u0600' <= ch <= '\u06ff' for ch in t)
    la = any('a' <= ch.lower() <= 'z' for ch in t)
    if ar and la: return "mixed"
    if la: return "english"
    return "arabic"


import re

# Documented portion rule (the same table the app shows on the card):
#   kilo = 1000 g, gram = 1 g, half = 0.5, quarter = 0.25
#   a count unit (plate, cup, piece, loaf, spoon, sandwich, egg) = that many of
#   the dish's own stated portion.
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

def rule_grams(text, item_portion):
    """Expected grams for the phrase, from the documented rule only."""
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
            if w in ("شوية",):
                return 75.0
            return qty * item_portion
    return 1.0 * item_portion

cases = json.load(open(sys.argv[1], encoding="utf-8"))
rows = []
for c in cases:
    d = post(P, {"text": c["text"], "today": "2026-12-07", "hour": 14, "corrections": {}})
    got = d.get("items") or []
    got_names = [i["name"] for i in got]
    exp_names = [i["name"] for i in c["items"]]
    items_ok = sorted(got_names) == sorted(exp_names)
    qty_ok = items_ok
    if items_ok:
        by = {i["name"]: i for i in got}
        for e in c["items"]:
            g = by[e["name"]]["grams"]
            if abs(g - e["grams"]) > max(15, e["grams"] * 0.15):
                qty_ok = False
    exp_total = 0.0
    for e in c["items"]:
        r = catalog_row(e["name"])
        if r and r.get("g"):
            exp_total += r["k"] * e["grams"] / r["g"]
    got_total = sum(i["kcal"] for i in got)
    tot_ok = exp_total > 0 and abs(got_total - exp_total) <= exp_total * 0.15
    toks_all = [w.strip("«»،,.؟?!:") for w in re.split(r"\s+", c["text"])]
    n_qty = sum(1 for w in toks_all if w in AR_NUM or re.fullmatch(r"[0-9٠-٩]+", w))
    rule_ok = None
    if items_ok and n_qty <= 1:
        rule_ok = True
        by = {i["name"]: i for i in got}
        for e in c["items"]:
            r = catalog_row(e["name"])
            if not r:
                rule_ok = False
                continue
            want = rule_grams(c["text"], r.get("g") or 150)
            g = by[e["name"]]["grams"]
            if abs(g - want) > max(15, want * 0.15):
                rule_ok = False
    rows.append({"rule_ok": rule_ok, "text": c["text"], "reg": register(c["text"]), "items_ok": items_ok,
                 "qty_ok": qty_ok, "tot_ok": tot_ok, "got": got_names,
                 "exp": exp_names, "got_total": got_total, "exp_total": round(exp_total),
                 "unknown": d.get("unknown") or []})

n = len(rows)
def pct(k): return round(100.0 * sum(1 for r in rows if r[k]) / n, 1)
print("cases", n)
print("items", sum(1 for r in rows if r["items_ok"]), pct("items_ok"))
print("quantity", sum(1 for r in rows if r["qty_ok"]), pct("qty_ok"))
print("total", sum(1 for r in rows if r["tot_ok"]), pct("tot_ok"))
right = [r for r in rows if r["rule_ok"] is not None]
print("portion (documented rule, single-quantity cases with correct items)",
      sum(1 for r in right if r["rule_ok"]), "/", len(right),
      round(100.0 * sum(1 for r in right if r["rule_ok"]) / max(1, len(right)), 1))
print("skipped (several quantities in one sentence)", sum(1 for r in rows if r["rule_ok"] is None))
regs = {}
for r in rows:
    regs.setdefault(r["reg"], []).append(r)
for k, v in regs.items():
    print(k, len(v), "items", sum(1 for r in v if r["items_ok"]),
          "qty", sum(1 for r in v if r["qty_ok"]), "total", sum(1 for r in v if r["tot_ok"]))
print("--- misses")
for r in rows:
    if not (r["items_ok"] and r["qty_ok"] and r["tot_ok"]):
        print(" |", r["text"], "| got", r["got"], r["got_total"], "| exp", r["exp"], r["exp_total"],
              "| items", r["items_ok"], "qty", r["qty_ok"], "tot", r["tot_ok"], "| unk", r["unknown"])
json.dump(rows, open("tests/multi-result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
