#!/usr/bin/env python3
"""قياس المحلّل تحت طلبات متوازية: سطر لكل n، وتفصيل أول فشلين في كل جولة.

مش بيفشّل البناء لو فيه فشل — ده قياس، والنتيجة بتتقرا من اللوج.
"""
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

PARSE = "http://127.0.0.1:8812/parse"
TEXT = "اكلت ساندوتش كبدة وعليها طحينة"
LABEL = os.environ.get("PROBE_LABEL", "default")


def call(i):
    body = json.dumps({"text": TEXT, "today": "2026-12-26", "hour": 13}, ensure_ascii=False).encode()
    req = urllib.request.Request(PARSE, data=body, headers={"content-type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            r.read()
            return r.status, round(time.time() - t0, 2), ""
    except urllib.error.HTTPError as e:
        return e.code, round(time.time() - t0, 2), (e.read() or b"")[:200].decode("utf-8", "replace")
    except Exception as e:
        return "ERR", round(time.time() - t0, 2), str(e)[:120]


def main():
    s, t, body = call(0)
    print("[%s] cold start: status=%s t=%ss body=%s" % (LABEL, s, t, body[:120]))
    warmed = 0
    for k in range(40):
        s, t, _ = call(0)
        if s == 200:
            warmed = k + 1
            break
        time.sleep(0.5)
    print("[%s] warmup: requests_until_200=%d" % (LABEL, warmed))
    for n in (1, 2, 3, 4, 6, 8):
        for rd in range(3):
            with ThreadPoolExecutor(max_workers=n) as ex:
                res = list(ex.map(call, range(n)))
            ok = sum(1 for r in res if r[0] == 200)
            fails = [r for r in res if r[0] != 200]
            print("[%s] n=%d round=%d ok=%d fail=%d statuses=%s maxt=%ss"
                  % (LABEL, n, rd + 1, ok, len(fails), [r[0] for r in res], max(r[1] for r in res)))
            for f in fails[:2]:
                print("    fail_detail: status=%s t=%ss body=%s" % (f[0], f[1], f[2]))


if __name__ == "__main__":
    main()
