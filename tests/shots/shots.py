#!/usr/bin/env python3
"""عميل CDP صغير: بيفتح كروم على المنفذ، بيعمل خطوات على الصفحة، وبيصوّر."""
import base64
import json
import os
import socket
import struct
import subprocess
import sys
import time
import urllib.request

PORT = 9333
PROFILE = "/tmp/cdp-profile"


def start_chrome():
    subprocess.run(["pkill", "-f", "remote-debugging-port=%d" % PORT], check=False)
    time.sleep(0.4)
    cmd = [
        "google-chrome", "--headless=new", "--no-first-run", "--no-default-browser-check",
        "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
        "--window-size=390,844", "--user-data-dir=" + PROFILE,
        "--remote-debugging-port=%d" % PORT, "about:blank",
    ]
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/json/version" % PORT, timeout=1) as r:
                return json.loads(r.read().decode())
        except Exception:
            time.sleep(0.3)
    raise RuntimeError("chrome did not start")


def tabs():
    with urllib.request.urlopen("http://127.0.0.1:%d/json/list" % PORT, timeout=5) as r:
        return json.loads(r.read().decode())


class WS:
    def __init__(self, url):
        _, rest = url.split("://", 1)
        hostport, path = rest.split("/", 1)
        host, port = hostport.split(":")
        self.s = socket.create_connection((host, int(port)), timeout=20)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            "GET /" + path + " HTTP/1.1\r\nHost: " + hostport +
            "\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: " + key +
            "\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.s.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(4096)
        self.buf = buf.split(b"\r\n\r\n", 1)[1]
        self.msg_id = 0

    def _recv(self, n):
        while len(self.buf) < n:
            self.buf += self.s.recv(65536)
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send(self, text):
        data = text.encode()
        header = b"\x81"
        ln = len(data)
        if ln < 126:
            header += struct.pack("!B", 0x80 | ln)
        elif ln < 65536:
            header += struct.pack("!BH", 0x80 | 126, ln)
        else:
            header += struct.pack("!BQ", 0x80 | 127, ln)
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.s.sendall(header + mask + masked)

    def recv(self):
        b1, b2 = self._recv(2)
        opcode = b1 & 0x0F
        ln = b2 & 0x7F
        if ln == 126:
            ln = struct.unpack("!H", self._recv(2))[0]
        elif ln == 127:
            ln = struct.unpack("!Q", self._recv(8))[0]
        payload = self._recv(ln)
        if opcode == 8:
            raise RuntimeError("socket closed")
        return payload.decode("utf-8", "replace")

    def call(self, method, params=None):
        self.msg_id += 1
        mid = self.msg_id
        self.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(str(msg["error"]))
                return msg.get("result", {})

    def eval(self, expr):
        r = self.call("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True})
        return r.get("result", {}).get("value")


def shot(ws, path):
    ws.call("Emulation.setDeviceMetricsOverride", {
        "width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True})
    time.sleep(0.6)
    r = ws.call("Page.captureScreenshot", {"format": "png"})
    with open(path, "wb") as f:
        f.write(base64.b64decode(r["data"]))
    print("saved", path, os.path.getsize(path))


def wait(ws, expr, timeout=8):
    end = time.time() + timeout
    while time.time() < end:
        if ws.eval(expr):
            return True
        time.sleep(0.2)
    return False


def type_send(ws, text):
    ws.eval("document.getElementById('text').value = %s" % json.dumps(text))
    ws.eval("document.getElementById('composer').requestSubmit()")
    time.sleep(1.6)


def main():
    start_chrome()
    tab = [t for t in tabs() if t["type"] == "page"][0]
    ws = WS(tab["webSocketDebuggerUrl"])
    ws.call("Page.enable")
    ws.call("Runtime.enable")
    ws.call("Emulation.setDeviceMetricsOverride", {
        "width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True})
    base = "http://127.0.0.1:8810"
    ws.call("Page.navigate", {"url": base + "/login.html"})
    time.sleep(1.2)
    ws.eval("document.getElementById('username').value = 'demo'")
    ws.eval("document.getElementById('password').value = 'demo1234'")
    ws.eval("document.getElementById('form').requestSubmit()")
    time.sleep(2.0)
    wait(ws, "!!document.getElementById('chat')")

    # 1) multi-item sentence
    type_send(ws, "اكلت نص كيلو فراخ مشوية وطبقين رز أبيض وكوباية شاي بلبن")
    wait(ws, "document.querySelectorAll('.card').length > 0")
    time.sleep(0.8)
    shot(ws, "/downloads/chat-1-multi.png")

    # 2) grams
    type_send(ws, "اكلت ٢٠٠ جرام رز أبيض و١٥٠ جرام فراخ")
    time.sleep(1.2)
    shot(ws, "/downloads/chat-2-grams.png")

    # 3) unsure case
    type_send(ws, "اكلت شوية ملوخية بالخضار وكوباية عصير")
    time.sleep(1.2)
    shot(ws, "/downloads/chat-3-unsure.png")

    # 4) correction flow: tap صحّح then pick a word then pick a food
    ws.eval("""
    (function(){
      const cards = document.querySelectorAll('.card');
      const last = cards[cards.length-1];
      const btns = last ? last.querySelectorAll('button') : [];
      for (const b of btns) { if (b.textContent.includes('صحّح')) { b.click(); return 'ok'; } }
      return 'no';
    })()""")
    time.sleep(1.0)
    ws.eval("""
    (function(){
      const cards = document.querySelectorAll('.card');
      const last = cards[cards.length-1];
      const b = last ? last.querySelector('button.chip') : null;
      if (b) { b.click(); return 'ok'; }
      return 'no';
    })()""")
    time.sleep(1.4)
    ws.eval("""
    (function(){
      const cards = document.querySelectorAll('.card');
      const last = cards[cards.length-1];
      const b = last ? last.querySelector('button.chip') : null;
      if (b) { b.click(); return 'ok'; }
      return 'no';
    })()""")
    time.sleep(2.6)
    shot(ws, "/downloads/chat-4-correct.png")
    print("done")


if __name__ == "__main__":
    main()
