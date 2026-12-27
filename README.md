# دفتر الأكل — نسخة الشات (v3)

دفتر أكل بالمصري: تكتب اللي أكلته، وهو يحسب السعرات بمصدرها.

## الشكل

الواجهة في `web/`، والباك في `services/`: أربع خدمات ميداد، كل واحدة برنامج
لوحده وبورت لوحده، وبيتكلموا HTTP بمنح معلنة.

| خدمة | بورت | شغلها | مين بيكلمها |
| --- | --- | --- | --- |
| gateway | 8810 | الجلسة وتوزيع الطلبات، وبيقدّم `web/` للمتصفح | المتصفح |
| parser | 8812 | يفهم الجملة المصرية ويطلع أكلات وكميات ووجبة | gateway |
| catalog | 8811 | جدول ٢٨٤ أكلة، بحث ومطابقة | parser + gateway |
| diary | 8813 | الحسابات والسطور والتصحيحات (SQLite) | gateway |

```
services/
  catalog/  main.md  midad.toml  lib/domain/food.md        lib/shared/format.md
  parser/   main.md  midad.toml  lib/domain/engine.md      lib/shared/format.md
  diary/    main.md  midad.toml  lib/domain/store.md       lib/shared/{auth,datear,format}.md  data/
  gateway/  main.md  midad.toml                            lib/shared/{auth,datear,format}.md
web/        index  login  register  month  card  design  +  app.css  app.js  icon.svg
shared/     النسخة الأم لـ format.md و datear.md و auth.md
tests/      cases/ (الجمل)  shots/ (سكرين شوت)  و run.py multi.py eval_live.py gen_eval_v2.py
docs/       BUILD-GUIDE.md  screenshots/  data/
scripts/    run-local.sh  test.sh  shared.py
midad-version.env  رقم مداد والـsha والحجم (تعريف واحد للبناء ولمحلي)
vendor/     LICENSE-midad  (الباينري بيتنزّل وقت البناء، مش محفوظ هنا)
```

## القواعد

1. **`main.md` مسارات بس.** بيقرا الطلب، ينده دالة، يرجّع الرد. مفيش حساب جواه.
2. **`lib/domain/` منطق الخدمة.** دوال خالصة: مفيش شبكة، مفيش داتابيز، مفيش وقت،
   عشان تتختبر لوحدها. الملف اسمه على اللي جواه: `food` الجدول، `engine` قواعد
   الفهم، `store` الوصول للداتابيز.
3. **`lib/shared/` نسخ، مش كود.** كل ملف فيها لازم يكون بايت-بايت زي نظيره في
   `shared/`. ممنوع تتعدل النسخة: عدّل `shared/` وبعدها
   `python3 scripts/shared.py sync`، و`check` هو اللي بيثبت إن مفيش نسخة اختلفت
   أو نسخة ميتة مش مستوردة.
4. **`web/` الواجهة.** متعرفش حاجة عن الداتابيز ولا عن أسماء الجداول، بتكلم الـAPI بس.
5. **كل رقم بيتحسب في مكان واحد.** الحساب في مداد، والواجهة بتعرض اللي جه منه بس.

الملفات المشتركة بتتنسخ لأن مداد مفيهوش package manager، والاستيراد اللي بيطلع
بره فولدر المشروع بياخد تحذير W002. البوابة استثناء واحد: بتقدّم `web/` من
`static: "../../web"`، وده ملفات ثابتة مش استيراد.

الـruntime بتاع مداد **بيتنزّل وقت البناء** من إصدار الفريق على GitLab
(`gitlab.com/midadlang/midad`)، والبناء بيتحقق من تلات حاجات قبل ما يستخدمه:
**الرقم المنشور** اللي الفريق بيحطه في ملف `.sha256` جنب الأرشيف، **الحجم**،
و**sha256 بتاع الباينري نفسه** بعد فك الضغط — ولو أي واحد فيهم مختلف، البناء
بيقف بصوت عالي. الأرقام الثلاثة في مكان واحد: `midad-version.env`، وبيقراها
الـ`Dockerfile` و`scripts/get-midad.sh` مع بعض.

**التطبيق على مداد 0.12.2.** لسه فيه **٨٩ إعلان إهلاك** (`int` و`db.exec` و
`db.query` بقوا بيرجّعوا `result`): `int` شغال لحد **0.13**، و`db.exec`/`db.query`
لحد **1.0**. يعني الترقية الجاية مش مجرد تبديل باينري — لازم ترحيل للنداءات دي
قبل 0.13، وإلا الشجرة هتقع فجأة.

**الصورة ممنوعة تحتوي مترجم** (`cc`/`gcc`/`clang`/`build-essential`). السبب: مداد
بتبني الهاندلرز native لما تلاقي مترجم على الصندوق، والبناء المترجَم **بيرفض أي
عنوان غير عام** — يعني `http_request` على `127.0.0.1` بيرد **٥٠٠**. الخدمات
الأربع بتتكلم مع بعض على 127.0.0.1، فمترجم واحد في الصورة بيقفل كل نداء محلي.
وعشان الحماية متبقاش «مفيش مترجم بالصدفة»، كل تشغيل بيمرّر
**`--no-native-handlers`** صريح (في `docker-entrypoint.sh`، و`scripts/run-local.sh`،
و`scripts/ci.sh`).

**البناء محتاج شبكة** (خطوة تنزيل مداد). اللي بيشتغل محلي: `scripts/get-midad.sh`
بينزّل نفس الباينري بنفس التحقق، وبعدها `MIDAD=/tmp/midad/midad scripts/run-local.sh`.

مداد MIT، والنص في `vendor/LICENSE-midad`.

## التشغيل

```bash
scripts/run-local.sh          # يشغّل الأربعة، وبعدها افتح http://127.0.0.1:8810
MIDAD=/tmp/midad/midad scripts/run-local.sh   # لو midad مش في الـPATH
curl -s http://127.0.0.1:8810/health          # حالة الأربع خدمات في رد واحد
```

أول مرة؟ اعمل حساب من صفحة التسجيل، وابدأ تكتب أكلك.

## القياس

```bash
scripts/test.sh                              # نسخ shared + midad check + الخمس مجموعات
python3 tests/run.py                         # ٤٦ جملة (اتكتبت قبل التظبيط)
python3 tests/run.py tests/cases/holdout.json  # ٢٧ جملة (اتكتبت بعد التصليحات)
python3 tests/run.py tests/cases/blind.json    # ٢٠ جملة عميا، اتشغلت مرة واحدة
python3 tests/multi.py tests/cases/multi-unseen.json
python3 tests/eval_live.py https://<host> tests/cases/eval-v2-170.json /tmp/eval.json
python3 tests/shots/shots.py                 # ٤ سكرين شوت ٣٩٠×٨٤٤
```

`scripts/test.sh` بيشغّل الخدمات بنفسه ويقفلها في الآخر، فمحتاج البورتات
8810-8813 فاضية.

## اللي كل خدمة بتعمله بالتفصيل

- **parser**: تطبيع الحروف، فصل الأكلات على «و» والفواصل، أرقام عربية وكلمات
  (نص، ربع، طبقين، معلقتين، ٣ حبات)، تحويل الوحدات (كيلو/جرام/وحدة) لوزن
  الحصة في الجدول، نفي ومسح واستعلام، وقت (الصبح/بالليل/امبارح/أول امبارح)،
  وتصحيحات المستخدم بتتطبق قبل المطابقة.
- **catalog**: ٢٨٤ أكلة بأسمائها وألقابها، مطابقة على أطول عبارة، تسامح مع
  «و» وال التعريف و«ة/ه» والجمع (‑ات/‑ين)، وبحث مرتب.
- **diary**: PBKDF2 ٦٠٠ ألف لفة، جلسة صف في الداتابيز، مسح ناعم وتراجع،
  شهر كامل، وتصحيحات محفوظة لكل مستخدم.
- **gateway**: كوكي الجلسة، وكل رد فاشل بيقول اسم الخدمة اللي وقعت بالعربي (٥٠٣).

## النشر

`Dockerfile` بيبني صورة واحدة فيها الأربع خدمات و`web/`، و`docker-entrypoint.sh`
بيشغّلهم من `services/` ويحط البوابة على `$PORT`. قاعدة بيانات الدفتر على قرص دائم
متعرّف على `/app/diary/data` من لوحة الاستضافة، فالمدخل بيعمل symlink من
`services/diary/data` على المسار ده؛ التفاصيل في `docs/BUILD-GUIDE.md`. النشر على Railway من نفس
الريبو، والـauto-deploy متفعّل على `main`. القرارات والغلطات اللي كلّفت وقت في
`docs/BUILD-GUIDE.md`.
