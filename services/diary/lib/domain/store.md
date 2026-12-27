---
midad: "0.1"
module: store
---

# مخزن الدفتر

قاعدة SQLite واحدة في `data/diary.db`. أربع جداول: الحسابات، الجلسات، السطور،
وتصحيحات المستخدم. كل صف أكل معلّم بصاحبه (`user_id`) وكل قراءة وكتابة في
البرنامج بتفلتر عليه، فمفيش طلب من غير جلسة بيوصل لصف.

الحذف ناعم: الصف بياخد `deleted_ms` بدل ما يتمسح، والتراجع بيرجّعه.

```fn
function open(): number {
  return db.open("data/diary.db");
}
```

```fn
function setup(c: number): boolean {
  db.exec(c, "create table if not exists users (id integer primary key, username text not null unique, hash text not null, goal integer not null default 2200, mode text not null default 'keep', made_ms integer not null default 0)", []);
  db.exec(c, "create table if not exists sessions (sid text primary key, user_id integer not null, made_ms integer not null)", []);
  db.exec(c, "create table if not exists entries (id integer primary key, user_id integer not null, day text not null, meal text not null, name text not null, unit text not null default '', portions real not null default 1, kcal integer not null default 0, made_ms integer not null default 0, deleted_ms integer not null default 0)", []);
  db.exec(c, "create table if not exists corrections (user_id integer not null, phrase text not null, name text not null, unit text not null default '', kcal integer not null default 0, grams integer not null default 150, made_ms integer not null default 0, primary key (user_id, phrase))", []);
  db.exec(c, "create index if not exists entries_user_day on entries (user_id, day)", []);
  db.exec(c, "create index if not exists sessions_user on sessions (user_id)", []);
  // عمود «تقدير»: قواعد البيانات القديمة مش فيها العمود، بنضيفه مرة واحدة لو ناقص.
  let cols = db.query(c, "pragma table_info(entries)", []);
  let has_est = false;
  for r in cols {
    if str(get(r, "name")) == "est" {
      has_est = true;
    }
  }
  if (not has_est) {
    db.exec(c, "alter table entries add column est integer not null default 0", []);
  }
  // عمود «من عندك»: التصحيح اللي المستخدم علّمه بنفسه (سعرات كتبها هو) بيتعلّم بحاجة.
  let ccols = db.query(c, "pragma table_info(corrections)", []);
  let has_own = false;
  for r2 in ccols {
    if str(get(r2, "name")) == "own" {
      has_own = true;
    }
  }
  if (not has_own) {
    db.exec(c, "alter table corrections add column own integer not null default 0", []);
  }
  return true;
}
```

```fn
function user_count(c: number): number {
  let rows = db.query(c, "select count(*) as n from users", []);
  if (len(rows) == 0) {
    return 0;
  }
  return int_or(str(unwrap_or(get(at(rows, 0), "n"), 0)), 0);
}
```

```fn
function create_user(c: number, username: string, hash: string, goal: number, mode: string): number {
  db.exec(c, "insert into users (username, hash, goal, mode, made_ms) values (?, ?, ?, ?, ?)", [username, hash, goal, mode, time.now()]);
  let rows = db.query(c, "select id from users where username = ?", [username]);
  if (len(rows) == 0) {
    return 0;
  }
  return int_or(str(unwrap_or(get(at(rows, 0), "id"), 0)), 0);
}
```

```fn
function find_user(c: number, username: string): map {
  let rows = db.query(c, "select id, username, hash, goal, mode from users where username = ?", [username]);
  if (len(rows) == 0) {
    return {};
  }
  return at(rows, 0);
}
```

```fn
function user_by_id(c: number, uid: number): map {
  let rows = db.query(c, "select id, username, goal, mode from users where id = ?", [uid]);
  if (len(rows) == 0) {
    return {};
  }
  return at(rows, 0);
}
```

```fn
function new_session(c: number, uid: number, sid: string): boolean {
  db.exec(c, "insert into sessions (sid, user_id, made_ms) values (?, ?, ?)", [sid, uid, time.now()]);
  return true;
}
```

```fn
function session_user(c: number, sid: string): map {
  if (len(sid) < 8) {
    return {};
  }
  let rows = db.query(c, "select user_id from sessions where sid = ?", [sid]);
  if (len(rows) == 0) {
    return {};
  }
  return user_by_id(c, int_or(str(unwrap_or(get(at(rows, 0), "user_id"), 0)), 0));
}
```

```fn
function end_session(c: number, sid: string): boolean {
  db.exec(c, "delete from sessions where sid = ?", [sid]);
  return true;
}
```

```fn
function add_entry(c: number, uid: number, day: string, meal: string, name: string, unit: string, portions: float, kcal: number, est: number): number {
  db.exec(c, "insert into entries (user_id, day, meal, name, unit, portions, kcal, est, made_ms, deleted_ms) values (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)", [uid, day, meal, name, unit, portions, kcal, est, time.now()]);
  let rows = db.query(c, "select id from entries where user_id = ? order by id desc limit 1", [uid]);
  if (len(rows) == 0) {
    return 0;
  }
  return int_or(str(unwrap_or(get(at(rows, 0), "id"), 0)), 0);
}
```

```fn
function day_entries(c: number, uid: number, day: string): list {
  return db.query(c, "select id, meal, name, unit, portions, kcal, est, made_ms from entries where user_id = ? and day = ? and deleted_ms = 0 order by id", [uid, day]);
}
```

```fn
function entry(c: number, uid: number, id: number): map {
  let rows = db.query(c, "select id, day, meal, name, unit, portions, kcal, est, deleted_ms from entries where user_id = ? and id = ?", [uid, id]);
  if (len(rows) == 0) {
    return {};
  }
  return at(rows, 0);
}
```

```fn
function update_entry(c: number, uid: number, id: number, portions: float, kcal: number): boolean {
  db.exec(c, "update entries set portions = ?, kcal = ? where user_id = ? and id = ?", [portions, kcal, uid, id]);
  return true;
}
```

```fn
function update_row(c: number, uid: number, id: number, name: string, meal: string, portions: float, kcal: number, est: number): boolean {
  db.exec(c, "update entries set name = ?, meal = ?, portions = ?, kcal = ?, est = ? where user_id = ? and id = ?", [name, meal, portions, kcal, est, uid, id]);
  return true;
}
```

```fn
function soft_delete(c: number, uid: number, id: number): boolean {
  db.exec(c, "update entries set deleted_ms = ? where user_id = ? and id = ?", [time.now(), uid, id]);
  return true;
}
```

```fn
function restore(c: number, uid: number, id: number): boolean {
  db.exec(c, "update entries set deleted_ms = 0 where user_id = ? and id = ?", [uid, id]);
  return true;
}
```

```fn
function last_deleted(c: number, uid: number): map {
  let rows = db.query(c, "select id, day, meal, name, portions, kcal from entries where user_id = ? and deleted_ms > 0 order by deleted_ms desc limit 1", [uid]);
  if (len(rows) == 0) {
    return {};
  }
  return at(rows, 0);
}
```

```fn
function month_rows(c: number, uid: number, from_day: string, to_day: string): list {
  return db.query(c, "select day, meal, sum(kcal) as kcal, count(*) as n from entries where user_id = ? and day >= ? and day <= ? and deleted_ms = 0 group by day, meal order by day", [uid, from_day, to_day]);
}
```

```fn
function save_correction(c: number, uid: number, phrase: string, name: string, unit: string, kcal: number, grams: number, own: number): boolean {
  db.exec(c, "insert or replace into corrections (user_id, phrase, name, unit, kcal, grams, own, made_ms) values (?, ?, ?, ?, ?, ?, ?, ?)", [uid, phrase, name, unit, kcal, grams, own, time.now()]);
  return true;
}
```

```fn
function corrections(c: number, uid: number): map {
  let rows = db.query(c, "select phrase, name, unit, kcal, grams, own from corrections where user_id = ?", [uid]);
  let out = {};
  for r in rows {
    let c2 = {};
    c2 = put(c2, "name", str(get(r, "name")));
    c2 = put(c2, "unit", str(get(r, "unit")));
    c2 = put(c2, "kcal", int_or(str(get(r, "kcal")), 0));
    c2 = put(c2, "grams", int_or(str(get(r, "grams")), 150));
    c2 = put(c2, "own", int_or(str(get(r, "own")), 0));
    out = put(out, str(get(r, "phrase")), c2);
  }
  return out;
}
```

```fn
function user_hash(c: number, uid: number): string {
  let rows = db.query(c, "select hash from users where id = ?", [uid]);
  if (len(rows) == 0) {
    return "";
  }
  return str(get(at(rows, 0), "hash"));
}
```

```fn
function rows_with(c: number, sql: string, uid: number): number {
  let rows = db.query(c, sql, [uid]);
  if (len(rows) == 0) {
    return 0;
  }
  return int_or(str(unwrap_or(get(at(rows, 0), "n"), 0)), 0);
}
```

## الحذف الحقيقي والتصدير

الحذف اللي فوق ناعم، وده صح للتراجع. لكن الحساب نفسه لما صاحبه يطلبه بيتشال:
سطوره، تصحيحاته، جلساته، والصف بتاعه. مفيش حذف مباشر على الفوليوم من بره —
الباب هو اللي بيمسح، وبيرجّع عدد اللي اتمسح من كل جدول عشان يبان إنه مسح فعلًا.

وفي باب تاني جنبه: **التصفير** — بيمسح السطور والتصحيحات بس، ويسيب الحساب
وجلساته. ده للي عايز يبدأ من أول وجديد من غير ما يعمل حساب جديد.

التصدير بيقرا السطور والتصحيحات في نفس اللحظة (transaction واحد)، فالملف
اللي بينزل هو صورة واحدة، مش نص كتابة.

```fn
function purge_user(c: number, uid: number): map {
  let n_entries = rows_with(c, "select count(*) as n from entries where user_id = ?", uid);
  let n_corr = rows_with(c, "select count(*) as n from corrections where user_id = ?", uid);
  let n_sessions = rows_with(c, "select count(*) as n from sessions where user_id = ?", uid);
  let n_users = rows_with(c, "select count(*) as n from users where id = ?", uid);
  db.exec(c, "delete from entries where user_id = ?", [uid]);
  db.exec(c, "delete from corrections where user_id = ?", [uid]);
  db.exec(c, "delete from sessions where user_id = ?", [uid]);
  db.exec(c, "delete from users where id = ?", [uid]);
  let out = {};
  out = put(out, "entries", n_entries);
  out = put(out, "corrections", n_corr);
  out = put(out, "sessions", n_sessions);
  out = put(out, "users", n_users);
  return out;
}
```

```fn
function reset_user(c: number, uid: number): map {
  let n_entries = rows_with(c, "select count(*) as n from entries where user_id = ?", uid);
  let n_corr = rows_with(c, "select count(*) as n from corrections where user_id = ?", uid);
  db.exec(c, "delete from entries where user_id = ?", [uid]);
  db.exec(c, "delete from corrections where user_id = ?", [uid]);
  let out = {};
  out = put(out, "entries", n_entries);
  out = put(out, "corrections", n_corr);
  return out;
}
```

```fn
function snapshot_begin(c: number): boolean {
  db.exec(c, "begin immediate", []);
  return true;
}
```

```fn
function snapshot_end(c: number): boolean {
  db.exec(c, "commit", []);
  return true;
}
```

```fn
function export_entries(c: number, uid: number): list {
  return db.query(c, "select day, meal, name, unit, portions, kcal, est, made_ms from entries where user_id = ? order by id", [uid]);
}
```

```fn
function export_corrections(c: number, uid: number): list {
  return db.query(c, "select phrase, name, unit, kcal, grams, own, made_ms from corrections where user_id = ? order by phrase", [uid]);
}
```

```fn
function import_entry(c: number, uid: number, day: string, meal: string, name: string, unit: string, portions: float, kcal: number, est: number, made_ms: number): number {
  let rows = db.query(c, "select id from entries where user_id = ? and day = ? and meal = ? and name = ? and portions = ? and kcal = ? and made_ms = ?", [uid, day, meal, name, portions, kcal, made_ms]);
  if (len(rows) > 0) {
    return 0;
  }
  db.exec(c, "insert into entries (user_id, day, meal, name, unit, portions, kcal, est, made_ms, deleted_ms) values (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)", [uid, day, meal, name, unit, portions, kcal, est, made_ms]);
  return 1;
}
```

```fn
function import_correction(c: number, uid: number, phrase: string, name: string, unit: string, kcal: number, grams: number, own: number, made_ms: number): number {
  let rows = db.query(c, "select phrase from corrections where user_id = ? and phrase = ?", [uid, phrase]);
  if (len(rows) > 0) {
    return 0;
  }
  db.exec(c, "insert into corrections (user_id, phrase, name, unit, kcal, grams, own, made_ms) values (?, ?, ?, ?, ?, ?, ?, ?)", [uid, phrase, name, unit, kcal, grams, own, made_ms]);
  return 1;
}
```
