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
  put(m, "error", "خدمة " + service + " مش شغالة دلوقتي. جرّب تاني بعد شوية.");
  put(m, "service", service);
  return m;
}
```

```route:GET /manifest.webmanifest
let man = {};
put(man, "name", "دفتر الأكل");
put(man, "short_name", "دفتر الأكل");
put(man, "description", "دفتر أكل بالمصري: اكتب اللي أكلته وهو يحسب السعرات بمصدرها.");
put(man, "lang", "ar-EG");
put(man, "dir", "rtl");
put(man, "start_url", "/");
put(man, "scope", "/");
put(man, "display", "standalone");
put(man, "background_color", "#faf7f2");
put(man, "theme_color", "#1f6f4a");
let icons = [];
let ic = {};
put(ic, "src", "/icon.svg");
put(ic, "sizes", "any");
put(ic, "type", "image/svg+xml");
put(ic, "purpose", "any maskable");
push(icons, ic);
put(man, "icons", icons);
return respond(200, man, {"content-type": "application/manifest+json"});
```

```route:GET /sw.js
let js = "self.addEventListener('install',function(e){self.skipWaiting();});self.addEventListener('activate',function(e){self.clients.claim();});self.addEventListener('fetch',function(e){});";
return respond(200, js, {"content-type": "application/javascript"});
```

```route:GET /health
let cat = http_get("http://127.0.0.1:8811/health");
let par = http_get("http://127.0.0.1:8812/health");
let dia = http_get("http://127.0.0.1:8813/health");
let out = {};
put(out, "ok", not is_none(cat) and not is_none(par) and not is_none(dia));
put(out, "service", "gateway");
put(out, "catalog", not is_none(cat));
put(out, "parser", not is_none(par));
put(out, "diary", not is_none(dia));
return respond(200, out);
```

```route:POST /api/register
let payload = {};
put(payload, "username", bget(req, "username"));
put(payload, "password", bget(req, "password"));
put(payload, "goal", bget(req, "goal"));
put(payload, "mode", bget(req, "mode"));
let raw = http_post("http://127.0.0.1:8813/register", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الحساب"));
}
let j = as_json(raw);
let token = str(unwrap_or(get(j, "token"), ""));
if (len(token) == 0) {
  return respond(200, {"ok": false, "error": str(unwrap_or(get(j, "error"), "مش قادر أعمل الحساب."))});
}
let out = {};
put(out, "ok", true);
put(out, "username", str(unwrap_or(get(j, "username"), "")));
put(out, "goal", int_or(str(unwrap_or(get(j, "goal"), 2200)), 2200));
return respond(200, out, {"set-cookie": auth.set_cookie("sid", token, 2592000)});
```

```route:POST /api/login
let username = bget(req, "username");
let password = bget(req, "password");
let payload = {};
put(payload, "username", username);
put(payload, "password", password);
let raw = http_post("http://127.0.0.1:8813/login", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الحساب"));
}
let j = as_json(raw);
let token = str(unwrap_or(get(j, "token"), ""));
if (len(token) == 0) {
  return respond(401, {"error": str(unwrap_or(get(j, "error"), "الاسم أو كلمة السر غلط."))});
}
let out = {};
put(out, "ok", true);
put(out, "username", str(unwrap_or(get(j, "username"), username)));
put(out, "goal", int_or(str(unwrap_or(get(j, "goal"), 2200)), 2200));
return respond(200, out, {"set-cookie": auth.set_cookie("sid", token, 2592000)});
```

```route:POST /api/setup
let payload = {};
put(payload, "username", bget(req, "username"));
put(payload, "password", bget(req, "password"));
put(payload, "goal", bget(req, "goal"));
put(payload, "mode", bget(req, "mode"));
let raw = http_post("http://127.0.0.1:8813/setup", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الحساب"));
}
let j = as_json(raw);
let token = str(unwrap_or(get(j, "token"), ""));
if (len(token) == 0) {
  return respond(400, {"error": str(unwrap_or(get(j, "error"), "مش قادر أعمل الحساب."))});
}
let out = {};
put(out, "ok", true);
put(out, "username", str(unwrap_or(get(j, "username"), "")));
put(out, "goal", int_or(str(unwrap_or(get(j, "goal"), 2200)), 2200));
return respond(200, out, {"set-cookie": auth.set_cookie("sid", token, 2592000)});
```

```route:POST /api/logout
let sid = sid_of(req);
if (len(sid) > 0) {
  let payload = {};
  put(payload, "token", sid);
  http_post("http://127.0.0.1:8813/logout", json.stringify(payload), "application/json");
}
return respond(200, {"ok": true}, {"set-cookie": auth.clear_cookie("sid")});
```

```route:GET /api/me
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(200, {"ok": false});
}
let q1 = {};
put(q1, "token", sid);
put(q1, "what", "me");
let raw = http_post("http://127.0.0.1:8813/q", json.stringify(q1), "application/json");
if (is_none(raw)) {
  return respond(503, down("الحساب"));
}
let j = as_json(raw);
return respond(200, j);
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
put(q2, "token", sid);
put(q2, "what", "corrections");
let corr = http_post("http://127.0.0.1:8813/q", json.stringify(q2), "application/json");
let corrections = {};
if (not is_none(corr)) {
  let cj = as_json(corr);
  let cm = get(cj, "corrections");
  if (type_of(cm) == "map") {
    corrections = cm;
  }
}
let payload = {};
put(payload, "text", text);
put(payload, "today", datear.today());
put(payload, "hour", datear.hour_now());
put(payload, "corrections", corrections);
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
put(payload, "token", sid);
put(payload, "day", str(unwrap_or(get(body, "day"), "")));
put(payload, "meal", str(unwrap_or(get(body, "meal"), "")));
put(payload, "items", get(body, "items"));
let raw = http_post("http://127.0.0.1:8813/addmany", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الدفتر"));
}
return respond(200, as_json(raw));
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
let payload = {};
put(payload, "token", sid);
put(payload, "phrase", phrase);
put(payload, "name", name);
put(payload, "unit", unit);
put(payload, "kcal", kcal);
put(payload, "grams", grams);
let raw = http_post("http://127.0.0.1:8813/correction", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الدفتر"));
}
let out = as_json(raw);
put(out, "unit", unit);
put(out, "kcal", kcal);
put(out, "grams", grams);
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
put(q3, "token", sid);
put(q3, "what", "day");
put(q3, "date", d);
let raw = http_post("http://127.0.0.1:8813/q", json.stringify(q3), "application/json");
if (is_none(raw)) {
  return respond(503, down("الدفتر"));
}
return respond(200, as_json(raw));
```

```route:POST /api/delete
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let payload = {};
put(payload, "token", sid);
put(payload, "id", bget(req, "id"));
let raw = http_post("http://127.0.0.1:8813/delete", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الدفتر"));
}
return respond(200, as_json(raw));
```

```route:POST /api/undo
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let payload = {};
put(payload, "token", sid);
put(payload, "id", bget(req, "id"));
let raw = http_post("http://127.0.0.1:8813/undo", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الدفتر"));
}
return respond(200, as_json(raw));
```

```route:GET /api/month
let sid = sid_of(req);
if (len(sid) == 0) {
  return respond(401, {"error": "لازم تدخل الأول."});
}
let mq = {};
put(mq, "token", sid);
put(mq, "what", "month");
put(mq, "month", qget(req, "month"));
let raw = http_post("http://127.0.0.1:8813/q", json.stringify(mq), "application/json");
if (is_none(raw)) {
  return respond(503, down("الدفتر"));
}
return respond(200, as_json(raw));
```

```route:GET /api/search
let q = qget(req, "q");
if (len(q) == 0) {
  return respond(200, {"items": []});
}
let payload = {};
put(payload, "q", q);
put(payload, "limit", 8);
let raw = http_post("http://127.0.0.1:8811/search", json.stringify(payload), "application/json");
if (is_none(raw)) {
  return respond(503, down("الجدول"));
}
return respond(200, as_json(raw));
```
