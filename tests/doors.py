#!/usr/bin/env python3
"""بوابين الحساب: الحذف الحقيقي، والتصفير، والتصدير، والاستعادة.

الاختبار بيسأل قاعدة البيانات نفسها بعد كل خطوة، مش بس بيشوف رد ٢٠٠:
- الحذف بكلمة سر غلط مايمسحش حاجة.
- الحذف الصح بيشيل سطور الحساب وتصحيحاته وجلساته وصفه — والصفوف مش موجودة في SQLite.
- التصفير بيشيل السطور والتصحيحات بس، والحساب لسه بيدخل واليوم فاضي.
- التصدير بينزل صورة، والاستعادة بترجّع السطر بعد ما الحساب اتمسح.
"""
import http.cookiejar
import json
import os
import random
import sqlite3
import sys
import urllib.error
import urllib.request

GW = os.environ.get("GW", "http://127.0.0.1:8810")
DB = os.environ.get("DIARY_DB", "services/diary/data/diary.db")
DAY = "2026-12-25"
PW = "Daftar-test-9"
fails = []


def check(cond, msg):
    if cond:
        print("  ✓ " + msg)
    else:
        print("  ✗ " + msg)
        fails.append(msg)


def count(sql, args=()):
    c = sqlite3.connect(DB)
    try:
        return c.execute(sql, args).fetchone()[0]
    finally:
        c.close()


def uid_of(username):
    c = sqlite3.connect(DB)
    try:
        row = c.execute("select id from users where username = ?", (username,)).fetchone()
    finally:
        c.close()
    return row[0] if row else 0


class Client:
    def __init__(self):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def _call(self, req):
        try:
            with self.op.open(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode() or "{}")

    def post(self, path, body):
        return self._call(urllib.request.Request(
            GW + path, data=json.dumps(body, ensure_ascii=False).encode(),
            headers={"content-type": "application/json"}))

    def get(self, path):
        return self._call(urllib.request.Request(GW + path))


def main():
    tag = str(random.randint(100000, 999999))
    user_a = "wipe" + tag
    user_b = "rest" + tag
    export_path = "/tmp/daftar-export-%s.json" % tag
    a = Client()

    print("١) حساب فيه سطور وتصحيح")
    st, j = a.post("/api/register", {"username": user_a, "password": PW, "goal": 2200, "mode": "keep"})
    check(j.get("ok") is True, "الحساب اتعمل: %s" % user_a)
    uid = uid_of(user_a)
    check(uid > 0, "صف الحساب موجود في users (id=%s)" % uid)
    items = [
        {"name": "بيض مقلي", "unit": "بيضة", "portions": 2, "kcal": 155, "est": 0},
        {"name": "عيش بلدي", "unit": "رغيف", "portions": 2, "kcal": 240, "est": 0},
        {"name": "زبادي", "unit": "كوباية", "portions": 1, "kcal": 120, "est": 0},
    ]
    st, j = a.post("/api/confirm", {"day": DAY, "meal": "فطار", "items": items})
    check(j.get("ok") is True and len(j.get("ids") or []) == 3, "تلات سطور اتسجلوا")
    a.post("/api/correct", {"phrase": "سوانع", "name": "كوارع"})
    check(count("select count(*) from entries where user_id = ?", (uid,)) == 3, "الداتابيز فيها ٣ سطور للأكل")
    check(count("select count(*) from corrections where user_id = ?", (uid,)) == 1, "والداتابيز فيها تصحيح واحد")

    print("٢) التصدير")
    st, exp = a.post("/api/export", {})
    check(exp.get("ok") is True and exp.get("version") == 1, "الملف اتنزل (version 1)")
    check(len(exp.get("entries") or []) == 3, "الملف فيه ٣ سطور")
    check(len(exp.get("corrections") or []) == 1, "والملف فيه التصحيح")
    with open(export_path, "w", encoding="utf-8") as f:
        json.dump(exp, f, ensure_ascii=False, indent=1)

    print("٣) الحذف بكلمة سر غلط")
    st, j = a.post("/api/wipe", {"password": "not-the-password"})
    check(j.get("ok") is not True, "الطلب اترفض")
    st, day = a.get("/api/day?date=" + DAY)
    check(len(day.get("entries") or []) == 3, "والسطور زي ما هي (٣)")
    check(count("select count(*) from users where id = ?", (uid,)) == 1, "وصف الحساب لسه موجود")

    print("٤) الحذف الصح")
    st, j = a.post("/api/wipe", {"password": PW})
    check(j.get("ok") is True, "الحذف اتنفذ")
    check(j.get("entries") == 3, "اتمسح ٣ سطور (زي اللي اتقال)")
    check(j.get("corrections") == 1, "واتمسح تصحيح واحد")
    check(j.get("users") == 1, "والرد قال إنه مسح صف الحساب نفسه (users=1)")
    check(count("select count(*) from entries where user_id = ?", (uid,)) == 0, "SQLite: مفيش سطر واحد باقي")
    check(count("select count(*) from corrections where user_id = ?", (uid,)) == 0, "SQLite: مفيش تصحيح باقي")
    check(count("select count(*) from sessions where user_id = ?", (uid,)) == 0, "SQLite: مفيش جلسة باقية")
    check(count("select count(*) from users where id = ?", (uid,)) == 0, "SQLite: صف الحساب نفسه مش موجود")
    st, day = a.get("/api/day?date=" + DAY)
    check(day.get("ok") is not True, "والجلسة القديمة مش بتفتح اليوم")
    st, j = a.post("/api/login", {"username": user_a, "password": PW})
    check(st == 401 and j.get("ok") is not True, "والدخول بالاسم ده بقى مرفوض")

    print("٥) الاستعادة على حساب جديد")
    b = Client()
    st, j = b.post("/api/register", {"username": user_b, "password": PW, "goal": 2000, "mode": "lose"})
    check(j.get("ok") is True, "حساب جديد: %s" % user_b)
    uid_b = uid_of(user_b)
    data = json.load(open(export_path, encoding="utf-8"))
    st, j = b.post("/api/import", {"data": data})
    check(j.get("ok") is True and j.get("entries") == 3, "الملف رجّع ٣ سطور")
    check(j.get("corrections") == 1, "ورَجّع التصحيح")
    st, day = b.get("/api/day?date=" + DAY)
    rows = day.get("entries") or []
    check(len(rows) == 3, "واليوم بقى فيه ٣ سطور")
    names = sorted(r["name"] for r in rows)
    check(names == sorted(i["name"] for i in items), "والأسماء هي هي: %s" % "، ".join(names))
    check(sum(int(r["kcal"]) for r in rows) == sum(i["kcal"] for i in items), "والسعرات هي هي")
    check(count("select count(*) from corrections where user_id = ?", (uid_b,)) == 1, "SQLite: التصحيح رجع للحساب الجديد")
    st, j = b.post("/api/import", {"data": data})
    check(j.get("ok") is True and j.get("entries") == 0 and j.get("skipped") == 4, "الاستعادة التانية مش بتكرر حاجة (0 جديد، 4 متخطي)")
    st, day = b.get("/api/day?date=" + DAY)
    check(len(day.get("entries") or []) == 3, "ولسه ٣ سطور، مش ٦")

    print("٦) التصفير: البيانات بتتمسح والحساب بيفضل")
    anon = Client()
    st, j = anon.post("/api/reset", {"password": PW})
    check(st == 401 and j.get("ok") is not True, "من غير جلسة: 401")
    st, j = b.post("/api/reset", {"password": "not-the-password"})
    check(j.get("ok") is not True, "بكلمة سر غلط: اترفض")
    check(count("select count(*) from entries where user_id = ?", (uid_b,)) == 3, "والسطور زي ما هي (٣)")
    st, j = b.post("/api/reset", {"password": PW})
    check(j.get("ok") is True, "التصفير اتنفذ")
    check(j.get("entries") == 3, "اتمسح ٣ سطور (زي اللي اتقال)")
    check(j.get("corrections") == 1, "واتمسح تصحيح واحد")
    check(count("select count(*) from entries where user_id = ?", (uid_b,)) == 0, "SQLite: مفيش سطر باقي")
    check(count("select count(*) from corrections where user_id = ?", (uid_b,)) == 0, "SQLite: مفيش تصحيح باقي")
    check(count("select count(*) from users where id = ?", (uid_b,)) == 1, "SQLite: صف الحساب لسه موجود")
    check(count("select count(*) from sessions where user_id = ?", (uid_b,)) > 0, "SQLite: والجلسة لسه موجودة")
    st, day = b.get("/api/day?date=" + DAY)
    check(day.get("ok") is True and len(day.get("entries") or []) == 0, "والجلسة لسه بتفتح اليوم، وفاضي")
    st, me = b.get("/api/me")
    check(me.get("ok") is True, "و/api/me لسه شغال")
    fresh = Client()
    st, j = fresh.post("/api/login", {"username": user_b, "password": PW})
    check(st == 200 and j.get("ok") is True, "والدخول بالحساب ده لسه شغال")
    st, day = fresh.get("/api/day?date=" + DAY)
    check(len(day.get("entries") or []) == 0, "ومن جلسة جديدة: اليوم فاضي")

    print("")
    if fails:
        print("فشل %d حاجة" % len(fails))
        return 1
    print("كل البوابين شغالين: الحذف بيمسح الحساب فعلًا، والتصفير بيسيب الحساب، والتصدير بيرجّع السطر.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
