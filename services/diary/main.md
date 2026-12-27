---
midad: "0.1"
module: main
imports:
  - ./lib/shared/auth.md
  - ./lib/shared/datear.md
  - ./lib/shared/format.md
  - ./lib/domain/store.md
permissions:
  listen: ["127.0.0.1:8813"]
  db: ["data/diary.db"]
---

# خدمة الدفتر (diary)

الخدمة الوحيدة اللي بتكتب في الداتابيز: الحسابات، الجلسات، سطور الأكل،
والتصحيحات اللي المستخدم بيعلمها. مفيش كلام عربي طبيعي هنا — دي شغلة المحلّل.

- `/setup` و`/login` و`/logout` و`/me` — الحساب والجلسة (كلمة السر PBKDF2،
  والجلسة صف في الداتابيز).
- `/add` و`/addmany` — تسجيل أكل.
- `/update` و`/delete` و`/undo` — تعديل، مسح ناعم، وتراجع.
- `/day` و`/month` — اليوم والشهر.
- `/correction` و`/corrections` — اللي المستخدم صحّحه، بيتخزن عشان المرة الجاية.
- `/export` و`/import` — نسخة من بيانات الحساب في ملف، واستعادتها على أي حساب.
- `/wipe` — حذف الحساب نفسه: سطوره وتصحيحاته وجلساته وصفه، بعد كلمة السر.
- `/reset` — تصفير البيانات: سطوره وتصحيحاته بس، والحساب وجلسته بيفضلوا.

الحذف اللي في `/delete` ناعم عشان التراجع، لكن `/wipe` حذف حقيقي: صفوف بتتشال
من الجداول، والرد بيقول عدد اللي اتمسح من كل جدول عشان يبان إنه مسح فعلًا.

كل مسار محتاج `token` (في البادي أو الكويري)، ومفيش صف بيتقري أو بيتكتب من غير
`user_id` بتاع صاحب التوكن.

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
function token_of(req: map): string {
  let t = bget(req, "token");
  if (len(t) == 0) {
    t = qget(req, "token");
  }
  return t;
}
```

```fn
function nobody(c: number): boolean {
  return store.user_count(c) == 0;
}
```

```fn
function me_of(c: number, req: map): map {
  let u = store.session_user(c, token_of(req));
  if (len(keys(u)) == 0) {
    return {};
  }
  return u;
}
```

```fn
// workaround: البوابة مابتشوفش حالة رد HTTP (مفيش دالة للحالة في مداد)، فبند الرد
// 200 وجوّاه code، والبوابة بتحوّله لحالة. **ده التفاف على نقص في اللغة، مش تصميم.**
function fail(code: number, msg: string): map {
  let m = {};
  m = put(m, "ok", false);
  m = put(m, "code", code);
  m = put(m, "error", msg);
  return m;
}
```

```fn
function num_of(v: string, d: float): float {
  return float_or(v, d);
}
```

```fn
function int_of(v: string, d: number): number {
  return int_or(v, d);
}
```

```route:GET /health
let hc = store.open();
store.setup(hc);
let n = store.user_count(hc);
db.close(hc);
return respond(200, {"ok": true, "service": "diary", "users": n});
```

```route:POST /setup
let c = store.open();
store.setup(c);
if (not nobody(c)) {
  db.close(c);
  return respond(200, {"ok": false, "error": "في حساب على الجهاز ده بالفعل. سجّل دخول بالاسم وكلمة السر بتوعك."});
}
let username = bget(req, "username");
let password = bget(req, "password");
let bad = auth.good_username(username);
if (len(bad) > 0) {
  db.close(c);
  return respond(200, fail(400, bad));
}
let badp = auth.good_password(password);
if (len(badp) > 0) {
  db.close(c);
  return respond(200, fail(400, badp));
}
let goal = int_of(bget(req, "goal"), 2200);
if (goal < 1200) {
  goal = 1200;
}
if (goal > 5000) {
  goal = 5000;
}
let mode = bget(req, "mode");
if (mode != "lose" and mode != "gain" and mode != "keep") {
  mode = "keep";
}
let uid = store.create_user(c, username, auth.hash_password(password), goal, mode);
let sid = auth.new_sid();
store.new_session(c, uid, sid);
db.close(c);
return respond(200, {"ok": true, "token": sid, "username": username, "goal": goal, "mode": mode});
```

```route:POST /register
let c = store.open();
store.setup(c);
let username = trim(bget(req, "username"));
let password = bget(req, "password");
let bad = auth.good_username(username);
if (len(bad) > 0) {
  db.close(c);
  return respond(200, {"ok": false, "error": bad});
}
let badp = auth.good_password(password);
if (len(badp) > 0) {
  db.close(c);
  return respond(200, {"ok": false, "error": badp});
}
let existing = store.find_user(c, username);
if (len(keys(existing)) > 0) {
  db.close(c);
  return respond(200, {"ok": false, "error": "الاسم «" + username + "» متاخد. جرّب اسم تاني."});
}
let goal = int_of(bget(req, "goal"), 2200);
if (goal < 1200) {
  goal = 1200;
}
if (goal > 5000) {
  goal = 5000;
}
let mode = bget(req, "mode");
if (mode != "lose" and mode != "gain" and mode != "keep") {
  mode = "keep";
}
let uid = store.create_user(c, username, auth.hash_password(password), goal, mode);
let sid = auth.new_sid();
store.new_session(c, uid, sid);
db.close(c);
return respond(200, {"ok": true, "token": sid, "username": username, "goal": goal, "mode": mode});
```

```route:POST /login
let c = store.open();
store.setup(c);
let username = bget(req, "username");
let password = bget(req, "password");
let u = store.find_user(c, username);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, {"ok": false, "reason": "no_user", "error": "مفيش حساب بالاسم «" + username + "». لو أول مرة، اعمل حساب جديد."});
}
if (not auth.verify_password(password, str(get(u, "hash")))) {
  db.close(c);
  return respond(200, {"ok": false, "reason": "bad_password", "error": "كلمة السر مش صح للاسم «" + username + "»."});
}
let sid = auth.new_sid();
store.new_session(c, int_of(str(get(u, "id")), 0), sid);
let out = {};
out = put(out, "ok", true);
out = put(out, "token", sid);
out = put(out, "username", str(get(u, "username")));
out = put(out, "goal", int_of(str(get(u, "goal")), 2200));
out = put(out, "mode", str(get(u, "mode")));
db.close(c);
return respond(200, out);
```

```route:POST /logout
let c = store.open();
store.setup(c);
store.end_session(c, token_of(req));
db.close(c);
return respond(200, {"ok": true});
```

```route:GET /me
let c = store.open();
store.setup(c);
let u = me_of(c, req);
let none = nobody(c);
db.close(c);
if (len(keys(u)) == 0) {
  return respond(200, {"ok": false, "nobody": none});
}
let out = {};
out = put(out, "ok", true);
out = put(out, "username", str(get(u, "username")));
out = put(out, "goal", int_of(str(get(u, "goal")), 2200));
out = put(out, "mode", str(get(u, "mode")));
return respond(200, out);
```

```route:POST /add
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let day = bget(req, "day");
if (len(day) != 10) {
  day = datear.today();
}
let meal = bget(req, "meal");
if (len(meal) == 0) {
  meal = "غدا";
}
let name = bget(req, "name");
if (len(name) == 0) {
  db.close(c);
  return respond(200, fail(400, "مفيش اسم أكل."));
}
let id = store.add_entry(c, uid, day, meal, name, bget(req, "unit"), num_of(bget(req, "portions"), 1.0), int_of(bget(req, "kcal"), 0), int_of(bget(req, "est"), 0));
db.close(c);
return respond(200, {"ok": true, "id": id});
```

```route:POST /addmany
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let body = get(req, "body");
let day = str(unwrap_or(get(body, "day"), ""));
if (len(day) != 10) {
  day = datear.today();
}
let meal = str(unwrap_or(get(body, "meal"), "غدا"));
if (len(meal) == 0) {
  meal = "غدا";
}
let items = get(body, "items");
if (type_of(items) != "list") {
  db.close(c);
  return respond(200, fail(400, "مفيش أكلات في الطلب."));
}
let ids = [];
let total = 0;
for it in items {
  let name = str(unwrap_or(get(it, "name"), ""));
  if (len(name) > 0) {
    let kcal = int_of(str(unwrap_or(get(it, "kcal"), 0)), 0);
    let id = store.add_entry(c, uid, day, meal, name, str(unwrap_or(get(it, "unit"), "")), num_of(str(unwrap_or(get(it, "portions"), 1)), 1.0), kcal, int_of(str(unwrap_or(get(it, "est"), 0)), 0));
    push(ids, id);
    total = total + kcal;
  }
}
db.close(c);
return respond(200, {"ok": true, "ids": ids, "kcal": total, "day": day, "meal": meal});
```

```route:POST /update
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let id = int_of(bget(req, "id"), 0);
let old = store.entry(c, uid, id);
if (len(keys(old)) == 0) {
  db.close(c);
  return respond(404, {"error": "السطر مش موجود."});
}
let p = num_of(bget(req, "portions"), num_of(str(get(old, "portions")), 1.0));
let k = int_of(bget(req, "kcal"), int_of(str(get(old, "kcal")), 0));
// السطر نفسه بيتعدّل: الاسم والوجبة، وعلامة التقدير بتروح لما يتحدد اسم من الجدول.
let name = bget(req, "name");
if (len(name) == 0) {
  name = str(get(old, "name"));
}
let meal = bget(req, "meal");
if (len(meal) == 0) {
  meal = str(get(old, "meal"));
}
let est = int_of(bget(req, "est"), int_of(str(get(old, "est")), 0));
store.update_row(c, uid, id, name, meal, p, k, est);
db.close(c);
return respond(200, {"ok": true, "id": id, "name": name, "meal": meal, "portions": p, "kcal": k, "est": est});
```

```route:POST /delete
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let id = int_of(bget(req, "id"), 0);
let old = store.entry(c, uid, id);
if (len(keys(old)) == 0) {
  db.close(c);
  return respond(404, {"error": "السطر مش موجود."});
}
store.soft_delete(c, uid, id);
db.close(c);
let out = {};
out = put(out, "ok", true);
out = put(out, "id", id);
out = put(out, "name", str(get(old, "name")));
return respond(200, out);
```

```route:POST /merge
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let body = get(req, "body");
let ids = get(body, "ids");
if (type_of(ids) != "list" or len(ids) < 2) {
  db.close(c);
  return respond(200, fail(400, "محتاج سطرين على الأقل."));
}
let rows = [];
for raw_id in ids {
  let one = store.entry(c, uid, int_of(str(raw_id), 0));
  if (len(keys(one)) > 0) {
    push(rows, one);
  }
}
if (len(rows) < 2) {
  db.close(c);
  return respond(404, {"error": "السطور مش موجودة."});
}
// أقدم سطر هو اللي بيفضل: وجبته زي ما هي، والمجموع بيتحط عليه.
let keep = at(rows, 0);
let keep_id = int_of(str(get(keep, "id")), 0);
for r in rows {
  let rid = int_of(str(get(r, "id")), 0);
  if (rid < keep_id) {
    keep = r;
    keep_id = rid;
  }
}
let name = str(get(keep, "name"));
let meal = str(get(keep, "meal"));
let portions = 0.0;
let kcal = 0;
let all_est = true;
for r in rows {
  portions = portions + num_of(str(get(r, "portions")), 1.0);
  kcal = kcal + int_of(str(get(r, "kcal")), 0);
  if int_of(str(get(r, "est")), 0) == 0 {
    all_est = false;
  }
}
// تقدير + حقيقة = حقيقة: العلامة بتروح لو أي سطر منهم كان من الجدول.
let est = 0;
if (all_est) {
  est = 1;
}
store.update_row(c, uid, keep_id, name, meal, portions, kcal, est);
for r in rows {
  let rid = int_of(str(get(r, "id")), 0);
  if (rid != keep_id) {
    store.soft_delete(c, uid, rid);
  }
}
db.close(c);
return respond(200, {"ok": true, "id": keep_id, "name": name, "meal": meal, "portions": portions, "kcal": kcal, "est": est});
```

```route:POST /undo
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let id = int_of(bget(req, "id"), 0);
let target = id;
if (target == 0) {
  let last = store.last_deleted(c, uid);
  target = int_of(str(unwrap_or(get(last, "id"), 0)), 0);
}
if (target == 0) {
  db.close(c);
  return respond(404, {"error": "مفيش حاجة ممسوحة ترجع."});
}
store.restore(c, uid, target);
db.close(c);
return respond(200, {"ok": true, "id": target});
```

```route:GET /day
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let day = qget(req, "date");
if (len(day) != 10) {
  day = datear.today();
}
let rows = store.day_entries(c, uid, day);
let goal = int_of(str(get(u, "goal")), 2200);
db.close(c);
let total = 0;
let by = {};
for r in rows {
  total = total + int_of(str(get(r, "kcal")), 0);
  let m = str(get(r, "meal"));
  let cur = int_of(str(unwrap_or(get(by, m), 0)), 0);
  by = put(by, m, cur + int_of(str(get(r, "kcal")), 0));
}
let out = {};
out = put(out, "ok", true);
out = put(out, "day", day);
out = put(out, "goal", goal);
out = put(out, "total", total);
out = put(out, "remaining", goal - total);
out = put(out, "by_meal", by);
out = put(out, "entries", rows);
return respond(200, out);
```

```route:GET /month
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let mk = qget(req, "month");
if (len(mk) != 7) {
  mk = datear.month_key(datear.today());
}
let first = mk + "-01";
let last = mk + "-" + str(datear.days_in_month(int_or(substr(mk, 0, 4), 2026), int_or(substr(mk, 5, 2), 1)));
let rows = store.month_rows(c, uid, first, last);
let goal = int_of(str(get(u, "goal")), 2200);
db.close(c);
let days = {};
for r in rows {
  let d = str(get(r, "day"));
  let cur = int_of(str(unwrap_or(get(days, d), 0)), 0);
  days = put(days, d, cur + int_of(str(get(r, "kcal")), 0));
}
let out = {};
out = put(out, "ok", true);
out = put(out, "month", mk);
out = put(out, "label", datear.month_label(mk));
out = put(out, "goal", goal);
out = put(out, "days", days);
return respond(200, out);
```

```route:POST /correction
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let phrase = bget(req, "phrase");
let name = bget(req, "name");
if (len(phrase) == 0 or len(name) == 0) {
  db.close(c);
  return respond(200, fail(400, "محتاج الكلمة اللي كتبتها والأكلة الصح."));
}
store.save_correction(c, uid, phrase, name, bget(req, "unit"), int_of(bget(req, "kcal"), 0), int_of(bget(req, "grams"), 150), int_of(bget(req, "own"), 0));
db.close(c);
return respond(200, {"ok": true, "phrase": phrase, "name": name});
```

```route:GET /corrections
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let m = store.corrections(c, int_of(str(get(u, "id")), 0));
db.close(c);
return respond(200, {"ok": true, "corrections": m});
```

```route:POST /q
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let goal = int_of(str(get(u, "goal")), 2200);
let what = bget(req, "what");
if (what == "me") {
  let out = {};
  out = put(out, "ok", true);
  out = put(out, "username", str(get(u, "username")));
  out = put(out, "goal", goal);
  out = put(out, "mode", str(get(u, "mode")));
  db.close(c);
  return respond(200, out);
}
if (what == "corrections") {
  let m = store.corrections(c, uid);
  db.close(c);
  return respond(200, {"ok": true, "corrections": m});
}
if (what == "month") {
  let mk = bget(req, "month");
  if (len(mk) != 7) {
    mk = datear.month_key(datear.today());
  }
  let first = mk + "-01";
  let last = mk + "-" + str(datear.days_in_month(int_or(substr(mk, 0, 4), 2026), int_or(substr(mk, 5, 2), 1)));
  let rows = store.month_rows(c, uid, first, last);
  db.close(c);
  let days = {};
  for r in rows {
    let d = str(get(r, "day"));
    let cur = int_of(str(unwrap_or(get(days, d), 0)), 0);
    days = put(days, d, cur + int_or(str(get(r, "kcal")), 0));
  }
  let out2 = {};
  out2 = put(out2, "ok", true);
  out2 = put(out2, "month", mk);
  out2 = put(out2, "label", datear.month_label(mk));
  out2 = put(out2, "goal", goal);
  out2 = put(out2, "days", days);
  return respond(200, out2);
}
let day = bget(req, "date");
if (len(day) != 10) {
  day = datear.today();
}
let rows = store.day_entries(c, uid, day);
db.close(c);
let total = 0;
let by = {};
for r in rows {
  total = total + int_of(str(get(r, "kcal")), 0);
  let m2 = str(get(r, "meal"));
  by = put(by, m2, int_or(str(unwrap_or(get(by, m2), 0)), 0) + int_or(str(get(r, "kcal")), 0));
}
let out3 = {};
out3 = put(out3, "ok", true);
out3 = put(out3, "day", day);
out3 = put(out3, "goal", goal);
out3 = put(out3, "total", total);
out3 = put(out3, "remaining", goal - total);
out3 = put(out3, "by_meal", by);
out3 = put(out3, "entries", rows);
return respond(200, out3);
```

```route:POST /wipe
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let pw = bget(req, "password");
if (len(pw) == 0) {
  db.close(c);
  return respond(200, fail(400, "الحذف محتاج كلمة السر بتاعتك تأكيد."));
}
if (not auth.verify_password(pw, store.user_hash(c, uid))) {
  db.close(c);
  return respond(200, fail(403, "كلمة السر مش صح. الحساب زي ما هو."));
}
let counts = store.purge_user(c, uid);
db.close(c);
let out = counts;
out = put(out, "ok", true);
out = put(out, "username", str(get(u, "username")));
return respond(200, out);
```

```route:POST /reset
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let pw = bget(req, "password");
if (len(pw) == 0) {
  db.close(c);
  return respond(200, fail(400, "التصفير محتاج كلمة السر بتاعتك تأكيد."));
}
if (not auth.verify_password(pw, store.user_hash(c, uid))) {
  db.close(c);
  return respond(200, fail(403, "كلمة السر مش صح. بياناتك زي ما هي."));
}
let counts = store.reset_user(c, uid);
db.close(c);
let out = counts;
out = put(out, "ok", true);
out = put(out, "username", str(get(u, "username")));
return respond(200, out);
```

```route:POST /export
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
// صورة واحدة: القراءتين في نفس اللحظة، مش نص كتابة.
store.snapshot_begin(c);
let rows = store.export_entries(c, uid);
let corr = store.export_corrections(c, uid);
store.snapshot_end(c);
let who = {};
who = put(who, "username", str(get(u, "username")));
who = put(who, "goal", int_of(str(get(u, "goal")), 2200));
who = put(who, "mode", str(get(u, "mode")));
let out = {};
out = put(out, "ok", true);
out = put(out, "app", "daftar-alakl");
out = put(out, "version", 1);
out = put(out, "exported_ms", time.now());
out = put(out, "user", who);
out = put(out, "entries", rows);
out = put(out, "corrections", corr);
db.close(c);
return respond(200, out);
```

```route:POST /import
let c = store.open();
store.setup(c);
let u = me_of(c, req);
if (len(keys(u)) == 0) {
  db.close(c);
  return respond(200, fail(401, "لازم تدخل الأول."));
}
let uid = int_of(str(get(u, "id")), 0);
let body = get(req, "body");
let data = get(body, "data");
if (type_of(data) != "map") {
  db.close(c);
  return respond(200, fail(400, "مفيش ملف نسخة في الطلب."));
}
let version = int_or(str(unwrap_or(get(data, "version"), 0)), 0);
if (version != 1) {
  db.close(c);
  return respond(200, fail(400, "الملف ده مش نسخة من دفتر الأكل (version 1)."));
}
let items = get(data, "entries");
if (type_of(items) != "list") {
  db.close(c);
  return respond(200, fail(400, "الملف مفيهوش سطور."));
}
let added = 0;
let skipped = 0;
for it in items {
  let name = str(unwrap_or(get(it, "name"), ""));
  let day = str(unwrap_or(get(it, "day"), ""));
  if (len(name) == 0 or len(day) != 10) {
    skipped = skipped + 1;
  } else {
    let meal = str(unwrap_or(get(it, "meal"), "غدا"));
    if (len(meal) == 0) {
      meal = "غدا";
    }
    let n = store.import_entry(c, uid, day, meal, name, str(unwrap_or(get(it, "unit"), "")), float_or(str(unwrap_or(get(it, "portions"), 1)), 1.0), int_or(str(unwrap_or(get(it, "kcal"), 0)), 0), int_or(str(unwrap_or(get(it, "est"), 0)), 0), int_or(str(unwrap_or(get(it, "made_ms"), 0)), 0));
    if (n == 1) {
      added = added + 1;
    } else {
      skipped = skipped + 1;
    }
  }
}
let cadd = 0;
let cskip = 0;
let corr = get(data, "corrections");
if (type_of(corr) == "list") {
  for cr in corr {
    let phrase = str(unwrap_or(get(cr, "phrase"), ""));
    let cname = str(unwrap_or(get(cr, "name"), ""));
    if (len(phrase) == 0 or len(cname) == 0) {
      cskip = cskip + 1;
    } else {
      let m = store.import_correction(c, uid, phrase, cname, str(unwrap_or(get(cr, "unit"), "")), int_or(str(unwrap_or(get(cr, "kcal"), 0)), 0), int_or(str(unwrap_or(get(cr, "grams"), 150)), 150), int_or(str(unwrap_or(get(cr, "own"), 0)), 0), int_or(str(unwrap_or(get(cr, "made_ms"), 0)), 0));
      if (m == 1) {
        cadd = cadd + 1;
      } else {
        cskip = cskip + 1;
      }
    }
  }
}
db.close(c);
let out = {};
out = put(out, "ok", true);
out = put(out, "entries", added);
out = put(out, "corrections", cadd);
out = put(out, "skipped", skipped + cskip);
return respond(200, out);
```
