---
midad: "0.1"
module: main
imports:
  - ./lib/shared/auth.md
  - ./lib/shared/datear.md
  - ./lib/shared/format.md
permissions:
  listen: ["127.0.0.1:8810"]
  net: ["http://127.0.0.1:8811", "http://127.0.0.1:8812", "http://127.0.0.1:8813"]
  fs_read: ["../../web/"]
static: "../../web"
---

# البوابة (gateway)

الواجهة اللي المستخدم بيكلمها. بتقدّم صفحة الشات من `static/`، وبتنادي التلات
خدمات التانية على 127.0.0.1:

- **المحلّل (8812)** — يفهم الجملة.
- **الدفتر (8813)** — يحفظ، يعدّل، يمسح، ويرجّع.
- **الجدول (8811)** — بيتكلم معاه المحلّل، والبوابة بتسأله عن البدائل لو
  المستخدم صحّح اسم أكلة.

البوابة مش بتفهم عربي ومش بتحفظ حاجة بنفسها. لو خدمة وقعت، الرد بيقول
اسمها بالعربي (٥٠٣) بدل ما يعلّق.

```fn
function bget(req: map, k: string): string {
  let b = get(req, "body");
  if (type_of(b) != "map") {
    return "";
  }
  return trim(str(unwrap_or(get(b, k), "")));
}
```

```fn
function qget(req: map, k: string): string {
  let q = get(req, "query");
  if (type_of(q) != "map") {
    return "";
  }
  return trim(str(unwrap_or(get(q, k), "")));
}
```

```fn
function sid_of(req: map): string {
  return auth.cookie_value(req, "sid");
}
```

```fn
function as_json(raw: option): map {
  let t = unwrap_or(raw, "");
  let j = json.parse(t);
  if (type_of(j) != "map") {
    return {};
  }
  return j;
}
```

```fn
function down(service: string): map {
  let m = {};
  m = put(m, "error", "خدمة " + service + " مش شغالة دلوقتي. جرّب تاني بعد شوية.");
  m = put(m, "service", service);
  return m;
}
```

```fn
// حالة الرد الحقيقية من الدفتر. `http_request` هي اللي بتخلي البوابة تشوفها:
// على 0.6/0.7 كان `http_post` بيرجع لا-شيء على أي رد مش 2xx، فكل ٤٠١ من الدفتر
// كان بيطلع «الخدمة واقفة» — رسالة بتكذب على اللي بيشوفها.
// العنوان بيتكتب حرفيًا عند كل نداء (مش متجمّع) عشان إذن الشبكة يفضل محدد
// على 8813 مش `net: ["*"]`.
function relay(r: result, service: string): map {
  if is_err(r) {
    return respond(503, down(service));
  }
  let ok = unwrap_or(r, {});
  let status = int_or(str(get(ok, "status")), 502);
  let body = json.parse(str(get(ok, "body")));
  if (type_of(body) != "map") {
    return respond(502, {"ok": false, "error": "الدفتر رد بحاجة مش مفهومة."});
  }
  return respond(status, body);
}
```

```fn
function relay_body(r: result, service: string): map {
  if is_err(r) {
    return {"status": 503, "body": {}};
  }
  let ok = unwrap_or(r, {});
  let status = int_or(str(get(ok, "status")), 502);
  let body = json.parse(str(get(ok, "body")));
  if (type_of(body) != "map") {
    return {"status": 502, "body": {}};
  }
  let out = {};
  out = put(out, "status", status);
  out = put(out, "body", body);
  return out;
}
```

```route:GET /manifest.webmanifest
let man = {};
man = put(man, "name", "دفتر الأكل");
man = put(man, "short_name", "دفتر الأكل");
man = put(man, "description", "دفتر أكل بالمصري: اكتب اللي أكلته وهو يحسب السعرات بمصدرها.");
man = put(man, "lang", "ar-EG");
man = put(man, "dir", "rtl");
man = put(man, "start_url", "/");
man = put(man, "scope", "/");
man = put(man, "display", "standalone");
man = put(man, "background_color", "#faf7f2");
man = put(man, "theme_color", "#1f6f4a");
let icons = [];
let ic = {};
ic = put(ic, "src", "/icon.svg");
ic = put(ic, "sizes", "any");
ic = put(ic, "type", "image/svg+xml");
ic = put(ic, "purpose", "any maskable");
push(icons, ic);
man = put(man, "icons", icons);
return respond(200, man, {"content-type": "application/manifest+json"});
```

```route:GET /sw.js
let js = "self.addEventListener('install',function(e){{self.skipWaiting();}});self.addEventListener('activate',function(e){{self.clients.claim();}});self.addEventListener('fetch',function(e){{}});";
return respond(200, js, {"content-type": "application/javascript"});
```

```route:GET /health
let cat = http_get("http://127.0.0.1:8811/health");
let par = http_get("http://127.0.0.1:8812/health");
let dia = http_get("http://127.0.0.1:8813/health");
let out = {};
out = put(out, "ok", not is_none(cat) and not is_none(par) and not is_none(dia));
out = put(out, "service", "gateway");
out = put(out, "catalog", not is_none(cat));
out = put(out, "parser", not is_none(par));
out = put(out, "diary", not is_none(dia));
return respond(200, out);
```

```route:POST /api/register
let payload = {};
payload = put(payload, "username", bget(req, "username"));
payload = put(payload, "password", bget(req, "password"));
payload = put(payload, "goal", bget(req, "goal"));
payload = put(payload, "mode", bget(req, "mode"));
let adr = http_request("POST", "http://127.0.0.1:8813/register", {"content-type": "application/json"}, json.stringify(payload), 5000);
let d = relay_body(adr, "الحساب");
if (int_or(str(get(d, "status")), 502) == 503) {
  return respond(503, down("الحساب"));
}
let j = get(d, "body");
let token = str(unwrap_or(get(j, "token"), ""));
if (len(token) == 0) {
  return respond(200, {"ok": false, "error": str(unwrap_or(get(j, "error"), "مش قادر أعمل الحساب."))});
}
let out = {};
out = put(out, "ok", true);
out = put(out, "username", str(unwrap_or(get(j, "username"), "")));
out = put(out, "goal", int_or(str(unwrap_or(get(j, "goal"), 2200)), 2200));
return respond(200, out, {"set-cookie": auth.set_cookie("sid", token, 2592000)});
```

```route:POST /api/login
let username = bget(req, "username");
let password = bget(req, "password");
let payload = {};
payload = put(payload, "username", username);
payload = put(payload, "password", password);
let adr = http_request("POST", "http://127.0.0.1:8813/login", {"content-type": "application/json"}, json.stringify(payload), 5000);
let d = relay_body(adr, "الحساب");
if (int_or(str(get(d, "status")), 502) == 503) {
  return respond(503, down("الحساب"));
}
let j = get(d, "body");
let token = str(unwrap_or(get(j, "token"), ""));
if (len(token) == 0) {
  return respond(401, {"error": str(unwrap_or(get(j, "error"), "الاسم أو كلمة السر غلط."))});
}
let out = {};
out = put(out, "ok", true);
out = put(out, "username", str(unwrap_or(get(j, "username"), username)));
out = put(out, "goal", int_or(str(unwrap_or(get(j, "goal"), 2200)), 2200));
return respond(200, out, {"set-cookie": auth.set_cookie("sid", token, 2592000)});
```

```route:POST /api/setup
let payload = {};
payload = put(payload, "username", bget(req, "username"));
payload = put(payload, "password", bget(req, "password"));
payload = put(payload, "goal", bget(req, "goal"));
payload = put(payload, "mode", bget(req, "mode"));
let adr = http_request("POST", "http://127.0.0.1:8813/setup", {"content-type": "application/json"}, json.stringify(payload), 5000);
let d = relay_body(adr, "الحساب");
if (int_or(str(get(d, "status")), 502) == 503) {
  return respond(503, down("الحساب"));
}
let j = get(d, "body");
let token = str(unwrap_or(get(j, "token"), ""));
if (len(token) == 0) {
  return respond(400, {"error": str(unwrap_or(get(j, "error"), "مش قادر أعمل الحساب."))});
}
let out = {};
out = put(out, "ok", true);
out = put(out, "username", str(unwrap_or(get(j, "username"), "")));
out = put(out, "goal", int_or(str(unwrap_or(get(j, "goal"), 2200)), 2200));
return respond(200, out, {"set-cookie": auth.set_cookie("sid", token, 2592000)});
```

```route:POST /api/logout
let sid = sid_of(req);
if (len(sid) > 0) {
  let payload = {};
  payload = put(payload, "token", sid);
  let ldr = http_request("POST", "http://127.0.0.1:8813/logout", {"content-type": "application/json"}, json.stringify(payload), 5000);
  let bye = relay_body(ldr, "الحساب");
  bye = put(bye, "done", true);
}
return respond(200, {"ok": true}, {"set-cookie": auth.clear_cookie("sid")});
```

```route:GET /api/me
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(200, {"ok": false});
}
let q1 = {};
q1 = put(q1, "token", sid);
q1 = put(q1, "what", "me");
// العنوان مكتوب حرفيًا في كل نداء للدفتر (مش متجمّع في متغير). مداد بترفض
// `http_request` بعنوان متجمّع إلا بإذن `net: ["*"]`، والتكرار البسيط ده أرخص
// من صلاحية شبكة مفتوحة. **مات«نضّف»ش التكرار ده بإذن شامل.**
let dr = http_request("POST", "http://127.0.0.1:8813/q", {"content-type": "application/json"}, json.stringify(q1), 5000);
return relay(dr, "الحساب");
```

```route:POST /api/chat
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let text = bget(req, "text");
if (len(text) == 0) {
  return respond(400, {"error": "اكتب اللي أكلته الأول."});
}
let q2 = {};
q2 = put(q2, "token", sid);
q2 = put(q2, "what", "corrections");
let qdr = http_request("POST", "http://127.0.0.1:8813/q", {"content-type": "application/json"}, json.stringify(q2), 5000);
let cd = relay_body(qdr, "الحساب");
let cj = get(cd, "body");
let corrections = {};
let cm = get(cj, "corrections");
if (type_of(cm) == "map") {
  corrections = cm;
}
let payload = {};
payload = put(payload, "text", text);
payload = put(payload, "today", datear.today());
payload = put(payload, "hour", datear.hour_now());
payload = put(payload, "corrections", corrections);
let raw = http_post("http://127.0.0.1:8812/parse", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("المحلّل"));
}
let j = as_json(raw);
if (len(keys(j)) == 0) {
  return respond(502, {"error": "المحلّل رد بحاجة مش مفهومة."});
}
return respond(200, j);
```

```route:POST /api/confirm
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let body = get(req, "body");
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "day", str(unwrap_or(get(body, "day"), "")));
payload = put(payload, "meal", str(unwrap_or(get(body, "meal"), "")));
payload = put(payload, "items", get(body, "items"));
let dr = http_request("POST", "http://127.0.0.1:8813/addmany", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/correct
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let phrase = bget(req, "phrase");
let name = bget(req, "name");
let unit = "";
let kcal = 0;
let grams = 150;
let item = http_post("http://127.0.0.1:8811/item", json.stringify({"name": name}), "application/json");
if (not is_none(item)) {
  let ij = as_json(item);
  if (len(keys(ij)) > 0) {
    let u1 = get(ij, "unit");
    if (is_none(u1)) {
      u1 = get(ij, "u");
    }
    let k1 = get(ij, "kcal");
    if (is_none(k1)) {
      k1 = get(ij, "k");
    }
    let g1 = get(ij, "grams");
    if (is_none(g1)) {
      g1 = get(ij, "g");
    }
    unit = str(unwrap_or(u1, ""));
    kcal = int_or(str(unwrap_or(k1, 0)), 0);
    grams = int_or(str(unwrap_or(g1, 150)), 150);
  }
}
// المستخدم رد بنفسه بكام سعرة؟ الرقم بتاعه هو، وبيتعلّم كده.
let own = 0;
let explicit = bget(req, "kcal");
if (len(explicit) > 0) {
  kcal = int_or(explicit, 0);
  own = 1;
  let un2 = bget(req, "unit");
  if (len(un2) > 0) {
    unit = un2;
  }
  if (len(unit) == 0) {
    unit = "حصة";
  }
  let gm2 = bget(req, "grams");
  if (len(gm2) > 0) {
    grams = int_or(gm2, 150);
  }
}
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "phrase", phrase);
payload = put(payload, "name", name);
payload = put(payload, "unit", unit);
payload = put(payload, "kcal", kcal);
payload = put(payload, "grams", grams);
payload = put(payload, "own", own);
let cdr = http_request("POST", "http://127.0.0.1:8813/correction", {"content-type": "application/json"}, json.stringify(payload), 5000);
let d = relay_body(cdr, "الدفتر");
let cstatus = int_or(str(get(d, "status")), 502);
if (cstatus == 503) {
  return respond(503, down("الدفتر"));
}
if (cstatus >= 400) {
  return respond(cstatus, get(d, "body"));
}
let out = get(d, "body");
out = put(out, "unit", unit);
out = put(out, "kcal", kcal);
out = put(out, "grams", grams);
return respond(200, out);
```

```route:GET /api/day
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let d = qget(req, "date");
if (len(d) != 10) {
  d = datear.today();
}
let q3 = {};
q3 = put(q3, "token", sid);
q3 = put(q3, "what", "day");
q3 = put(q3, "date", d);
let dr = http_request("POST", "http://127.0.0.1:8813/q", {"content-type": "application/json"}, json.stringify(q3), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/delete
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "id", bget(req, "id"));
let dr = http_request("POST", "http://127.0.0.1:8813/delete", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/update
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "id", bget(req, "id"));
payload = put(payload, "name", bget(req, "name"));
payload = put(payload, "meal", bget(req, "meal"));
payload = put(payload, "portions", bget(req, "portions"));
payload = put(payload, "kcal", bget(req, "kcal"));
payload = put(payload, "est", bget(req, "est"));
let dr = http_request("POST", "http://127.0.0.1:8813/update", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/merge
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let body = get(req, "body");
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "ids", get(body, "ids"));
let dr = http_request("POST", "http://127.0.0.1:8813/merge", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/undo
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "id", bget(req, "id"));
let dr = http_request("POST", "http://127.0.0.1:8813/undo", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:GET /api/month
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let mq = {};
mq = put(mq, "token", sid);
mq = put(mq, "what", "month");
mq = put(mq, "month", qget(req, "month"));
let dr = http_request("POST", "http://127.0.0.1:8813/q", {"content-type": "application/json"}, json.stringify(mq), 5000);
return relay(dr, "الدفتر");
```

```route:GET /api/search
let q = qget(req, "q");
if (len(q) == 0) {
  return respond(200, {"items": []});
}
let payload = {};
payload = put(payload, "q", q);
payload = put(payload, "limit", 8);
let raw = http_post("http://127.0.0.1:8811/search", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الجدول"));
}
return respond(200, as_json(raw));
```

```route:POST /api/wipe
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"ok": false, "error": "لازم تدخل الأول."});
}
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "password", bget(req, "password"));
let dr = http_request("POST", "http://127.0.0.1:8813/wipe", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/reset
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"ok": false, "error": "لازم تدخل الأول."});
}
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "password", bget(req, "password"));
let dr = http_request("POST", "http://127.0.0.1:8813/reset", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/export
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"ok": false, "error": "لازم تدخل الأول."});
}
let payload = {};
payload = put(payload, "token", sid);
let dr = http_request("POST", "http://127.0.0.1:8813/export", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```

```route:POST /api/import
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"ok": false, "error": "لازم تدخل الأول."});
}
let body = get(req, "body");
let payload = {};
payload = put(payload, "token", sid);
payload = put(payload, "data", get(body, "data"));
let dr = http_request("POST", "http://127.0.0.1:8813/import", {"content-type": "application/json"}, json.stringify(payload), 5000);
return relay(dr, "الدفتر");
```
