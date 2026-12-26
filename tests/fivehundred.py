#!/usr/bin/env python3
"""حارس اللوج: أي ٥٠٠ لازم يبان في لوج الخدمة، ومعاه سببه.

بنجيب ٥٠٠ بالعافية مش بالحمل: بنحط سيرفر بطيء مكان الجدول (٥ ثواني)، فنداء
`http_post` من المحلّل بيعدّي سقفه (٢٠٠٠ مللي) والمحلّل بيرد ٥٠٠. بعدين بنقرا
لوج المحلّل ونسأل تلات أسئلة:

  (أ) الحالة ٥xx (٥٠٠ من الـruntime أو ٥٠٣ من الكود)؟
  (ب) الجسم فيه سبب مكتوب؟
  (ج) اللوج فيه سطر للطلب ده بيسمّي النداء اللي وقع وسقفه؟

الحارس بيحمر على (ج) بس — (أ) و(ب) بيتطبعوا للعلم، ولو (أ) مش ٥٠٠ يبقى
الاختبار نفسه مش قادر يحكم وبيخرج بـ٢. السبب إن (أ) و(ب) شغالين النهاردة،
والناقص هو اللوج: ٥٠٠ بيعدّي من غير سطر واحد.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

PARSE = os.environ.get("PARSE", "http://127.0.0.1:8812/parse")
LOG = os.environ.get("PARSER_LOG", "/tmp/daftar-parser.log")
PORT = int(os.environ.get("CATALOG_PORT", "8811"))
SLOW_SECONDS = float(os.environ.get("SLOW_SECONDS", "5"))

STUB = '''
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        self.rfile.read(n)
        time.sleep(%f)
        body = json.dumps({"items": [], "name": ""}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass
HTTPServer(("127.0.0.1", %d), H).serve_forever()
''' % (SLOW_SECONDS, PORT)


def port_busy():
    import socket
    s = socket.socket()
    s.settimeout(0.5)
    try:
        s.connect(("127.0.0.1", PORT))
        return True
    except OSError:
        return False
    finally:
        s.close()


def post_parse():
    body = json.dumps({"text": "اكلت بيضة", "today": "2026-12-26", "hour": 13}, ensure_ascii=False).encode()
    req = urllib.request.Request(PARSE, data=body, headers={"content-type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, round(time.time() - t0, 3), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, round(time.time() - t0, 3), (e.read() or b"").decode("utf-8", "replace")


def main():
    if port_busy():
        print("الجدول لسه شغال على %d — الحارس محتاج المنفذ فاضي عشان يحط السيرفر البطيء." % PORT)
        return 2

    # بنسجّل آخر اللوج قبل الطلب، فالحكم يبقى على الطلب ده بس مش على تاريخ الملف كله.
    try:
        offset = os.path.getsize(LOG)
    except OSError:
        offset = 0

    stub = subprocess.Popen([sys.executable, "-c", STUB])
    try:
        for _ in range(40):
            if port_busy():
                break
            time.sleep(0.1)
        status, elapsed, body = post_parse()
    finally:
        stub.terminate()
        try:
            stub.wait(timeout=5)
        except Exception:
            stub.kill()

    try:
        with open(LOG, encoding="utf-8", errors="replace") as f:
            f.seek(offset)
            log = f.read()
    except OSError:
        log = ""

    reason_in_body = ("budget" in body) or ("http_post" in body) or ("الوقت" in body)
    lines = [ln for ln in log.splitlines() if ("/parse" in ln or "5" in ln or "catalog" in ln)]
    named = [ln for ln in lines if ("cap_ms=" in ln or "did not answer" in ln or "no answer" in ln or "/match" in ln)]

    print("(أ) الحالة: %s بعد %ss" % (status, elapsed))
    print("(ب) الجسم: %s" % (body[:160] or "(فاضي)"))
    print("(ج) سطور اللوج عن الطلب ده: %d، منها %d بسببه" % (len(lines), len(named)))
    for ln in lines[:5]:
        print("      | " + ln[:160])

    if status not in (500, 503):
        print("مش قادر أجيب ٥xx — الاختبار مش بيحكم. (الحالة %s)" % status)
        return 2
    if not reason_in_body:
        print("ملاحظة: الجسم مش بيسمّي سببه.")
    if not named:
        print("أحمر: ٥xx عدّى واللوج مفيهوش سطر بيقول سببه.")
        return 1
    print("أخضر: ٥xx ومسجّل بسببه في اللوج.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
