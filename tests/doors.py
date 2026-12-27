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
    def __init__(self, cookies=None):
        self.jar = http.cookiejar.CookieJar()
        for name, value in (cookies or {}).items():
            self.jar.set_cookie(http.cookiejar.Cookie(
                0, name, value, None, False, "127.0.0.1", False, False,
                "/", True, False, None, False, None, None, {}))
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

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




# ---------------------------------------------------------------------------
# حالات الرد: كوكي بايظ لازم يبقى ٤٠١، والدفتر الواقع لازم يبقى ٥٠٣.
#
# البوابة بتنادي الدفتر بـ`http_request` وبتقرا `status` منه. قبل كده كان
# `http_post` بيرجع لا-شيء على أي رد مش 2xx، فكل ٤٠١ من الدفتر كان بيطلع
# «خدمة الدفتر مش شغالة» — رسالة بتكذب على اللي بيشوفها وتودّي اللي بيصلّح
# يدوّر في المكان الغلط. الاختبار ده بيقيس الحالتين على **كل** روت بيعدل الدفتر:
#   PHASE=cookie  الدفتر شغال + كوكي بايظ  ⇒ ٤٠١ (مش ٥٠٣)
#   PHASE=down    الدفتر واقع  + جلسة صحيحة ⇒ ٥٠٣ (مش ٤٠١)
# اللي بيوقف الدفتر في المرحلة التانية هو scripts/ci.sh.
JAR = "/tmp/daftar-status-cookie.json"
BOGUS = "abcdefghijklmnopqrstuvwx"


def status_routes(day):
    return [
        ("GET /api/me", "get", "/api/me", None),
        ("GET /api/day", "get", "/api/day?date=" + day, None),
        ("GET /api/month", "get", "/api/month?month=" + day[:7], None),
        ("POST /api/confirm", "post", "/api/confirm",
         {"day": day, "meal": "فطار", "items": [{"name": "بيض مقلي", "unit": "بيضة", "portions": 1, "kcal": 155, "est": 0}]}),
        ("POST /api/correct", "post", "/api/correct", {"phrase": "سوانع", "name": "كوارع"}),
        ("POST /api/delete", "post", "/api/delete", {"id": 1}),
        ("POST /api/update", "post", "/api/update", {"id": 1, "portions": 2}),
        ("POST /api/merge", "post", "/api/merge", {"ids": [1, 2]}),
        ("POST /api/undo", "post", "/api/undo", {"id": 1}),
        ("POST /api/wipe", "post", "/api/wipe", {"password": "x"}),
        ("POST /api/reset", "post", "/api/reset", {"password": "x"}),
        ("POST /api/export", "post", "/api/export", {}),
        ("POST /api/import", "post", "/api/import", {"data": {"version": 1, "entries": [], "corrections": []}}),
    ]


def status_main():
    day = "2026-12-27"
    phase = os.environ.get("PHASE", "cookie")
    if phase == "cookie":
        print("حالات الرد ١) كوكي بايظ على كل روت بيعمل مع الدفتر ⇒ ٤٠١")
        anon = Client({"sid": BOGUS})
        for label, method, path, body in status_routes(day):
            st, j = anon.post(path, body) if method == "post" else anon.get(path)
            check(st == 401, "%s ⇒ %s (المتوقع ٤٠١)%s" % (
                label, st, "" if st == 401 else "  [%s]" % (j.get("error") or j)))
        tag = str(random.randint(100000, 999999))
        owner = Client()
        st, j = owner.post("/api/register", {"username": "status" + tag, "password": PW, "goal": 2200, "mode": "keep"})
        check(j.get("ok") is True, "حساب للاختبار التاني: status%s" % tag)
        with open(JAR, "w", encoding="utf-8") as f:
            json.dump({c.name: c.value for c in owner.jar}, f)
        st, j = owner.get("/api/day?date=" + day)
        check(st == 200 and j.get("ok") is True, "وجلسة صحيحة على دفتر شغال ⇒ ٢٠٠ (مش ٥٠٣)")
        print("")
        if fails:
            print("فشل %d حاجة" % len(fails))
            return 1
        print("الكوكي البايظ بيرد ٤٠١ على كل الروتات.")
        return 0

    print("حالات الرد ٢) الدفتر واقع + جلسة صحيحة ⇒ ٥٠٣")
    if not os.path.exists(JAR):
        print("  ✗ مفيش جلسة محفوظة من المرحلة الأولى (%s)" % JAR)
        return 1
    owner = Client(json.load(open(JAR, encoding="utf-8")))
    for label, method, path, body in status_routes(day):
        st, j = owner.post(path, body) if method == "post" else owner.get(path)
        check(st == 503, "%s ⇒ %s (المتوقع ٥٠٣)%s" % (
            label, st, "" if st == 503 else "  [%s]" % (j.get("error") or j)))
    print("")
    if fails:
        print("فشل %d حاجة" % len(fails))
        return 1
    print("والدفتر الواقع بيرد ٥٠٣ على كل الروتات — مش ٤٠١ كدابة.")
    return 0


if __name__ == "__main__":
    if os.environ.get("PHASE"):
        sys.exit(status_main())
    sys.exit(main())
