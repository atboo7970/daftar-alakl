import os
import sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import WS, start_chrome, shot, tabs, type_send

start_chrome()
tab = [t for t in tabs() if t["type"] == "page"][0]
ws = WS(tab["webSocketDebuggerUrl"])
ws.call("Page.enable"); ws.call("Runtime.enable")
ws.call("Emulation.setDeviceMetricsOverride", {"width":390,"height":844,"deviceScaleFactor":2,"mobile":True})
base = "http://127.0.0.1:8810"
ws.call("Page.navigate", {"url": base + "/login.html"})
time.sleep(1.2)
ws.eval("document.getElementById('username').value='demo'")
ws.eval("document.getElementById('password').value='demo1234'")
ws.eval("document.getElementById('form').requestSubmit()")
time.sleep(2.2)
type_send(ws, "اكلت نص كيلو فراخ مشوية وطبقين رز أبيض وكوباية شاي بلبن")
time.sleep(1.4)
shot(ws, "/downloads/ds-chat.png")
ws.call("Page.navigate", {"url": base + "/month.html"})
time.sleep(2.4)
shot(ws, "/downloads/ds-month.png")
ws.call("Page.navigate", {"url": base + "/design.html"})
time.sleep(1.6)
shot(ws, "/downloads/ds-design.png")
print("ok")
