#!/usr/bin/env python3
"""بوابة الـCI: بتشغّل مجموعات الحالات وبتفشل لو مجموعة نزلت أو ظهر جواب غلط جديد.

القاعدة اللي البوابة بتحرسها هي قاعدة المشروع: الجواب الغلط أسوأ من السؤال.
- «غلط» = المحلّل رجّع أكلة مش المتوقعة، أو رجّع أكلة زيادة. ده اللي بيفشّل البوابة.
- «سؤال» = المحلّل سأل بدل ما يخمّن. مسموح، وبيتعدّ.
- «ناقص» = مفيش أكلة ومفيش سؤال. مسموح لحد السقف المسجّل لكل مجموعة.

الأرضيات في `tests/cases/floors.json`. الأرضية بتتحرك لفوق بس: أي تحسين بيرفع
الرقم، وأي نزول بيفشّل البوابة. `--report` بيطبع الأرقام الحالية من غير ما يحكم.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = os.path.join(HERE, "cases")
PARSE = os.environ.get("PARSE", "http://127.0.0.1:8812/parse")
TODAY = "2026-12-09"
HOUR = 13


def norm(s):
    s = str(s)
    for a, b in [("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه")]:
        s = s.replace(a, b)
    return s.strip()


def parse(text, today=TODAY, tries=4):
    """بيسأل المحلّل، وبيعيد لو الخدمة ردت ٥٠٣ (الخدمة بتبقى مشغولة تحت الحمل)."""
    body = json.dumps({"text": text, "today": today, "hour": HOUR}, ensure_ascii=False).encode()
    last = None
    for i in range(tries):
        req = urllib.request.Request(PARSE, data=body, headers={"content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            # ٥٠٣ = خدمة مشغولة، و٥٠٠ في أول طلب بعد ما الخدمة تقوم = لسه بتسخّن.
            if e.code not in (500, 502, 503):
                raise
            last = e
        except urllib.error.URLError as e:
            last = e
        time.sleep(0.3 * (i + 1))
    raise last


def load(name):
    """بيرجّع (الحالات، اليوم اللي المجموعة اتكتبت عليه)."""
    with open(os.path.join(CASES, name + ".json"), encoding="utf-8") as f:
        spec = json.load(f)
    if isinstance(spec, dict):
        return spec["cases"], spec.get("today", TODAY)
    return spec, TODAY


def score_items(case, got, asks):
    """المجموعات القديمة: أكلات + حصص."""
    want = [(norm(i["name"]), float(i.get("portions", 1))) for i in case["items"]]
    have = [(norm(i.get("name")), float(i.get("portions", 1))) for i in (got.get("items") or [])]
    names_have = [n for n, _ in have]
    extra = [n for n in names_have if n not in [w for w, _ in want]]
    if extra:
        return "wrong", extra
    for wn, wp in want:
        if wn not in names_have:
            return ("ask" if asks else "miss"), [wn]
        hp = have[names_have.index(wn)][1]
        if abs(hp - wp) > 0.011:
            return "wrong", ["%s %s≠%s" % (wn, hp, wp)]
    return "ok", []


def score_name(case, got, asks):
    """مجموعات الصوت والأغلاط: اسم واحد متوقع."""
    exp = case.get("expect_name")
    items = got.get("items") or []
    if not items:
        return ("ask" if asks else "miss"), [exp]
    name = norm(items[0].get("name"))
    if name == norm(exp):
        return "ok", []
    return "wrong", ["%s→%s" % (exp, items[0].get("name"))]


def score_grams(case, got, asks):
    """مجموعات الجرامات: (اسم، جرام) بالترتيب."""
    want = [(norm(i["name"]), int(round(float(i["grams"])))) for i in case["items"]]
    have = [(norm(i.get("name")), int(round(float(i.get("grams") or 0)))) for i in (got.get("items") or [])]
    if not have:
        return ("ask" if asks else "miss"), [str(want)]
    if have == want:
        return "ok", []
    if [n for n, _ in have] == [n for n, _ in want]:
        return "wrong", ["جرامات %s≠%s" % (have, want)]
    return "wrong", ["%s≠%s" % (have, want)]


SCORERS = {"items": score_items, "name": score_name, "grams": score_grams}


def one(case, today, fn):
    try:
        got = parse(case["text"], today)
    except Exception as e:
        raise RuntimeError("الجملة اللي كسرت الطلب: %r — %s" % (case["text"], e))
    asks = got.get("asks") or []
    verdict, detail = fn(case, got, asks)
    return case["text"], verdict, detail, [a.get("word") for a in asks]


def run_set(name, kind):
    cases, today = load(name)
    fn = SCORERS[kind]
    cases = [c for c in cases if c.get("scored") is not False]
    counts = {"n": 0, "ok": 0, "wrong": 0, "ask": 0, "miss": 0}
    bad = []
    with ThreadPoolExecutor(max_workers=int(os.environ.get("GATE_WORKERS", "1"))) as pool:
        results = list(pool.map(lambda c: one(c, today, fn), cases))
    for text, verdict, detail, asks in results:
        counts["n"] += 1
        counts[verdict] += 1
        if verdict in ("wrong", "miss"):
            bad.append({"text": text, "verdict": verdict, "detail": detail, "asks": asks})
    return counts, bad


def main():
    report = "--report" in sys.argv
    floors = json.load(open(os.path.join(CASES, "floors.json"), encoding="utf-8"))
    sets = floors["sets"]
    red = []
    print("%-14s %5s %5s %6s %5s %5s" % ("المجموعة", "جمل", "صح", "غلط", "سأل", "ناقص"))
    for name in sets:
        spec = sets[name]
        counts, bad = run_set(name, spec["kind"])
        floor = spec["floor"]
        line = "%-14s %5d %5d %6d %5d %5d" % (name, counts["n"], counts["ok"], counts["wrong"], counts["ask"], counts["miss"])
        flags = []
        if counts["wrong"] > floor["wrong"]:
            flags.append("غلط %d > %d" % (counts["wrong"], floor["wrong"]))
        if counts["ok"] < floor["ok"]:
            flags.append("صح %d < %d" % (counts["ok"], floor["ok"]))
        if flags:
            red.append((name, flags, bad))
            line += "  ← أحمر: " + "، ".join(flags)
        print(line)
        if report:
            for b in bad:
                print("      %s %s %s" % (b["verdict"], b["text"], b["detail"]))
    if not red:
        known = []
        for name in sets:
            spec = sets[name]
            if spec["floor"]["wrong"] > 0:
                known.append("%s: %d" % (name, spec["floor"]["wrong"]))
        if known:
            print("\nمعروف ومثبّت في الأرضية (مش انحدار): " + " · ".join(known))
    if red:
        print("\nالبوابة حمرا:")
        for name, flags, bad in red:
            print("  %s — %s" % (name, "، ".join(flags)))
            for b in bad:
                print("      %s: %s → %s (سأل: %s)" % (b["verdict"], b["text"], b["detail"], b["asks"]))
        return 1
    print("\nالبوابة خضرا: مفيش جواب غلط جديد ومفيش مجموعة نزلت.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
