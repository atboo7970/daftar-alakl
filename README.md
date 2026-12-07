# دفتر الأكل — تطبيق كامل على midad

مثال حقيقي مبني على **midad 0.4.0**: أربع خدمات كل واحدة برنامج لوحده، واجهة شات بالعربي المصري، نظام تصميم، كتالوج ٢٧٣ أكلة، واختبارات. مش ديمو — ده تطبيق بنيته عشان أستخدمه.

بتكتب «اكلت نص كيلو فراخ مشوية وطبقين رز وشاي بلبن»، الخدمة تفهم الجملة، تطلع الأكلات والكميات، تحسب السعرات، وتوري مصدر كل رقم: إما USDA FoodData Central برقم `fdcId`، أو تقدير بيت بوزن الجزء مكتوب.

## الخدمات

| خدمة | بورت | شغلها | مين بيكلمها |
| --- | --- | --- | --- |
| `gateway` | 8810 | صفحة الشات، الجلسة، وتوزيع الطلبات | المتصفح |
| `parser` | 8812 | فهم الجملة المصرية: أكلات، كميات، وجبة، وقت | gateway |
| `catalog` | 8811 | ٢٧٣ أكلة بأسمائها وألقابها، مطابقة وبحث | parser + gateway |
| `diary` | 8813 | الحسابات، السطور، التصحيحات، الشهر | gateway |

كل خدمة ليها `midad.toml` و`main.md`، ومنحها معلنة في `permissions:` (listen/net) و`imports:` بين الملفات.

## التشغيل

```bash
# من جذر المستودع
for s in catalog parser diary gateway; do (cd $s && midad run . &); done

# التأكد إن الأربعة شغالين
curl -s http://127.0.0.1:8810/health

# افتح http://127.0.0.1:8810
# أول حساب بيتعمل من /setup، أو استخدم: demo / demo1234
```

الاختبارات:

```bash
python3 tests/run.py                      # ٤٦ جملة
python3 tests/run.py tests/holdout.json   # ٢٧ جملة اتكتبت بعد التصليحات
python3 tests/run.py tests/blind.json     # ٢٠ جملة عميا
```

## النشر (Deployment)

الأربع خدمات في حاوية واحدة: `docker-entrypoint.sh` بيشغّلهم، يستنى `/health`، وبعدها بيحوّل بورت الهوست للجيت واي.

```bash
docker build -t daftar-alakl .
docker run -p 8080:8080 daftar-alakl
```

### Render

1. **New → Web Service**، اربط المستودع، **Language: Docker**، **Instance Type: Free**.
2. **Auto-Deploy: Off** — الريبو ياخد كوميتات براحته، والريليز يطلع لما تقرر إنت.
3. **Health Check Path: `/health`**.

الريليز بطريقتين: زرار **Manual Deploy** من صفحة الخدمة، أو **Deploy Hook** (Settings → Deploy Hook) وبتضربه بـ `curl`. رابط الـ hook سر، مكانه الفولت مش الريبو.

حدود الخطة المجانية من توثيق Render (https://render.com/docs/free): نوم بعد ١٥ دقيقة من غير ترافيك وصحوة في حوالي دقيقة، قرص مؤقت فـ `diary/data/diary.db` بيضيع مع أي نشر أو restart أو نوم، مفيش ديسك دائم على المجاني، و٧٥٠ ساعة instance في الشهر. والـ auto-deploy خاصية Git provider؛ الخدمة المتوصلة برابط مستودع عام بتتنشر يدوي دايمًا (https://render.com/docs/deploys).

## المانيفست (PWA)

`/manifest.webmanifest` و`/sw.js` بيتقدّموا من راوت بـ `content-type` صح (`application/manifest+json` و`application/javascript`)، مش من خدمة الملفات الساكنة. ده التفاف على [midadlang/midad#48](https://github.com/midadlang/midad/issues/48) اللي بيخلي `.webmanifest` يتقدّم `application/octet-stream`، ومعاه التطبيق بيتثبت كـPWA على أي هوست.


## إيه اللي المثال ده بيوضحه

- أربع خدمات midad بتتكلم HTTP بمنح معلنة، كل واحدة برنامج مستقل وبورت مستقل.
- JSON في الاتجاهين، ومفيش قوالب سيرفر: صفحات HTML ثابتة و`app.js` بيرسم، والخدمات بترجع JSON.
- جلسة بكوكي وPBKDF2-SHA256 بـ٦٠٠ ألف لفة، وتخزين في ملف واحد.
- مطابقة عربي متسامحة: «و» و«ال» و«ة/ه» والجمع (‑ات/‑ين)، أرقام عربية وكلمات (نص، ربع، طبقين، معلقتين).
- تحويل وحدات لوزن الحصة، وتقدير بيت مكتوب على الكارت لكل رقم مش موثّق.
- نظام تصميم بـ CSS variables، logical properties، فاتح وغامق، شغال RTL على ٣٩٠px.
- PWA shell، صفحة شهر، وكارت مشاركة.

## اللي واجهناه وإحنا بنبني على midad 0.4.0

كل واحد فيهم اتفتح كـ issue في `midadlang/midad` بعد ما اتأكد من إعادة الإنتاج:

- [#36](https://github.com/midadlang/midad/issues/36) — `html:`: نص بين علامات اقتباس جوه hole في attribute بيتقرأ كـ«unclosed {{».
- [#37](https://github.com/midadlang/midad/issues/37) — تاج غير معروف في التمبليت بيتجاهل بصمت، فغلطة إملائية بتشيل بلوك من غير أي خطأ.
- [#38](https://github.com/midadlang/midad/issues/38) — `--native FN` بيترجم كل الدوال في الموديولات المستوردة، والخطأ مش بيقول موديول ولا دالة.
- [#39](https://github.com/midadlang/midad/issues/39) — map literal في الكود المترجم بيرفض قيم نصية، فالـ lookup tables مقفولة في native.
- [#40](https://github.com/midadlang/midad/issues/40) — W002 إنذار كاذب لما تشغّل ملف واحد جوه بروجكت رغم إن `midad.toml` معلّم الجذر.
- [#41](https://github.com/midadlang/midad/issues/41) — `str()` على option بيطبع `Some(12)` / `None`.
- [#45](https://github.com/midadlang/midad/issues/45) — `http_get`/`http_post` بيرفضوا URL متجمّع (E0300)، فأي خدمة مش قادرة تبعت query string.
- [#46](https://github.com/midadlang/midad/issues/46) — دالة اسمها `has` بتغطي `has(m, k)` والخطأ بيلوم الوسيط.
- [#47](https://github.com/midadlang/midad/issues/47) — `none` مش قيمة، والخطأ مش بيقول `is_none()`.
- [#48](https://github.com/midadlang/midad/issues/48) — `.webmanifest` بيتقدّم `application/octet-stream` فـ PWA مش بتتثبت.
- [PR #42](https://github.com/midadlang/midad/pull/42) — الـ FAQ بيسمي بلوك الأمر `command:` وهو `cmd`.

الطريقة اللي اشتغلنا بيها مع #45: كل نداء بين خدمتين POST بجسم JSON، حتى القراءات. ده التفاف مقصود، ومكتوب هنا عشان اللي يجي بعدنا يعرف إنه مش اختيار معماري.

## السعرات ومصدرها

- ٧٣ صنف من ٢٧٣ مسندين على USDA FoodData Central (SR Legacy, CSV) برقم `fdcId` متسجل في `catalog/lib/food.md`.
- ١٩٥ صنف تقدير بيت، وكل واحد مكتوب جنبه وزن الجزء. الأطباق المصرية المركبة (ملوخية، كشري، محشي) ملهاش مقابل في SR Legacy، فالتقدير أصدق من مطابقة غلط.
- المعدّلات (بالجبنة، بالسمنة، من غير سكر) بتتضاف بقيمة مكتوبة على الكارت كـ«مفترض»، مش بتتبلع بصمت.

## إصدارات وأوامر اتجربت

- midad **0.4.0** (الـ binary الرسمي).
- `midad check` في الأربع خدمات: ok.
- `python3 tests/run.py`: ٤٦/٤٦ أكلات، كمية، وجبة.
- holdout ٢٧/٢٧. blind ٢٠/٢٠ أكلات، ١٨/٢٠ كمية (الاختبارين الغلط كانوا توقعاتي أنا، مش البرنامج).
- المتصفح: Chrome headless، ٣٩٠×٨٤٤، deviceScaleFactor 2.

## الترخيص

MIT — شوف [LICENSE](LICENSE).

---

# daftar el-akl — a full app on midad

A real app built on **midad 0.4.0**: four services, an Egyptian-Arabic chat UI, a design system, a 273-row food catalog, and tests. Not a demo — I built it to use it.

Type "I ate half a kilo of grilled chicken, two plates of rice and a glass of tea with milk"; the services parse the sentence, extract dishes and quantities, cost the calories, and show the source of every number: either USDA FoodData Central with a real `fdcId`, or a house estimate with the portion weight stated.

## Services

| service | port | job | caller |
| --- | --- | --- | --- |
| `gateway` | 8810 | chat page, session, request fan-out | browser |
| `parser` | 8812 | Egyptian-Arabic sentence parsing | gateway |
| `catalog` | 8811 | 273 dishes with aliases, match and search | parser + gateway |
| `diary` | 8813 | accounts, entries, corrections, month view | gateway |

Each service has its own `midad.toml` and `main.md`, with declared `permissions:` (listen/net) and `imports:`.

## Run it

```bash
for s in catalog parser diary gateway; do (cd $s && midad run . &); done
curl -s http://127.0.0.1:8810/health
# open http://127.0.0.1:8810 — first account is created at /setup, or use: demo / demo1234
```

Tests:

```bash
python3 tests/run.py                      # 46 sentences
python3 tests/run.py tests/holdout.json   # 27 sentences written after the fixes
python3 tests/run.py tests/blind.json     # 20 blind sentences
```

## What it demonstrates

- Four midad services talking HTTP under declared permissions, each a separate program on its own port.
- JSON in both directions, no server templates: static HTML plus `app.js`, services return JSON.
- Cookie session with PBKDF2-SHA256 at 600k iterations, single-file persistence.
- Tolerant Arabic matching: «و», «ال», «ة/ه», plurals (‑ات/‑ين), Arabic-Indic digits and number words.
- Unit-to-portion conversion, and a stated house estimate on the card for every number that is not sourced.
- Design system with CSS variables, logical properties, light and dark, RTL at 390px.
- PWA shell, month view, share card.

## What we hit building this on midad 0.4.0

Filed upstream after reproducing each one:

- [#36](https://github.com/midadlang/midad/issues/36) `html:` reports a string literal inside an attribute hole as "unclosed {{".
- [#37](https://github.com/midadlang/midad/issues/37) an unknown block tag is silently ignored, so a typo deletes a block.
- [#38](https://github.com/midadlang/midad/issues/38) `--native FN` compiles every function in imported modules, and the error names neither module nor function.
- [#39](https://github.com/midadlang/midad/issues/39) a map literal refuses string values in compiled code, which blocks lookup tables.
- [#40](https://github.com/midadlang/midad/issues/40) W002 fires when running a single file inside a project.
- [#41](https://github.com/midadlang/midad/issues/41) `str()` of an option prints `Some(12)` / `None`.
- [#45](https://github.com/midadlang/midad/issues/45) `http_get`/`http_post` reject a URL built by concatenation (E0300), so a service cannot pass a query string.
- [#46](https://github.com/midadlang/midad/issues/46) a function named `has` shadows `has(m, k)` and the error blames the argument.
- [#47](https://github.com/midadlang/midad/issues/47) `none` is not a value and the error does not mention `is_none()`.
- [#48](https://github.com/midadlang/midad/issues/48) `.webmanifest` is served as `application/octet-stream`, so a PWA will not install.
- [PR #42](https://github.com/midadlang/midad/pull/42) the FAQ names the command block `command:` when it is `cmd`.

How we lived with #45: every inter-service call is a POST with a JSON body, including reads. A deliberate workaround, documented here so the next person knows it was not an architecture choice.

## Calories and their sources

- 78 of 273 rows are sourced from USDA FoodData Central (SR Legacy CSV), with the `fdcId` recorded in `catalog/lib/food.md`.
- 190 rows are house estimates, each with its portion weight stated. Egyptian composites have no SR Legacy equivalent, and an honest estimate beats a wrong match.
- Modifiers («بالجبنة», «بالسمنة», «من غير سكر») add a stated amount shown on the card as (مفترض), never swallowed silently.

## Versions and commands verified

- midad **0.4.0** (official binary).
- `midad check` in all four services: ok.
- `python3 tests/run.py`: 46/46 dishes, quantity, meal.
- holdout 27/27. blind 20/20 dishes, 18/20 quantity (the two misses were my own wrong arithmetic expectations, not the app).
- Browser: headless Chrome at 390x844, deviceScaleFactor 2.

## License

MIT — see [LICENSE](LICENSE).

### Deployment notes (English)

One container runs all four services; `docker-entrypoint.sh` starts them, waits for `/health`, then forwards the host's `$PORT` to the gateway. On Render: Docker language, Free instance, **Auto-Deploy: Off**, health check `/health`; release with Manual Deploy or the service's Deploy Hook URL (a secret, not in the repo). Free-plan limits come from Render's docs (https://render.com/docs/free): 15-minute spin-down, ~1 minute to wake, ephemeral filesystem so `diary/data/diary.db` is lost on redeploy/restart/spin-down, no persistent disk on Free, 750 instance hours per workspace per month. Auto-deploy needs a connected Git provider, and a service connected by public repository URL is always deployed manually (https://render.com/docs/deploys).

`/manifest.webmanifest` and `/sw.js` are served by routes with the right `content-type` instead of the static file server, which is the workaround for [midadlang/midad#48](https://github.com/midadlang/midad/issues/48) and makes the PWA installable on any host.
