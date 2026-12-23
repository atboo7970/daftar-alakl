---
midad: "0.1"
module: engine
imports:
  - ../shared/format.md
---

# محرّك الفهم

الجزء ده هو «العقل»: بياخد جملة مصرية واللي الجدول لقاه فيها، ويرجّع قرار:

- **نية الجملة**: تسجيل، ولا مسح، ولا سؤال، ولا نفي («مش أكلت»).
- **الوجبة واليوم**: من «الصبح» و«الضهر» و«بالليل» و«امبارح».
- **كل أكلة**: الكمية، والوحدة، والجرامات، والسعرات، وهل الكمية دي متأكدة ولا
  افتراضية.
- **اللي مش فاهمه**: كلمة مش في الجدول — بدل ما يخترع رقم، بيقول إنه مش عارفها.

كل الدوال هنا خالصة (من غير شبكة ومن غير داتا)، فبتتختبر لوحدها.

```fn
function num_words(): map {
  let m = {};
  m = put(m, "نص", 0.5);
  m = put(m, "نصف", 0.5);
  m = put(m, "ربع", 0.25);
  m = put(m, "واحد", 1);
  m = put(m, "واحده", 1);
  m = put(m, "اتنين", 2);
  m = put(m, "تنين", 2);
  m = put(m, "تلات", 3);
  m = put(m, "تلاته", 3);
  m = put(m, "ثلاثه", 3);
  m = put(m, "اربع", 4);
  m = put(m, "اربعه", 4);
  m = put(m, "خمس", 5);
  m = put(m, "خمسه", 5);
  m = put(m, "ست", 6);
  m = put(m, "سته", 6);
  m = put(m, "سبع", 7);
  m = put(m, "سبعه", 7);
  m = put(m, "تمان", 8);
  m = put(m, "تمانيه", 8);
  m = put(m, "تسع", 9);
  m = put(m, "تسعه", 9);
  m = put(m, "عشر", 10);
  m = put(m, "عشره", 10);
  m = put(m, "one", 1);
  m = put(m, "two", 2);
  m = put(m, "three", 3);
  m = put(m, "four", 4);
  m = put(m, "five", 5);
  m = put(m, "six", 6);
  m = put(m, "seven", 7);
  m = put(m, "eight", 8);
  m = put(m, "nine", 9);
  m = put(m, "ten", 10);
  m = put(m, "half", 0.5);
  m = put(m, "quarter", 0.25);
  m = put(m, "ثلاث", 3);
  m = put(m, "ثلاثا", 3);
  m = put(m, "اربع", 4);
  m = put(m, "اربعه", 4);
  m = put(m, "اربعا", 4);
  m = put(m, "خمس", 5);
  m = put(m, "خمسا", 5);
  m = put(m, "ستا", 6);
  m = put(m, "سبعا", 7);
  m = put(m, "ثمان", 8);
  m = put(m, "ثماني", 8);
  m = put(m, "ثمانيا", 8);
  m = put(m, "تسعا", 9);
  m = put(m, "عشرا", 10);
  m = put(m, "اثنتين", 2);
  m = put(m, "اثنين", 2);
  return m;
}
```

```fn
function duals(): map {
  let m = {};
  m = put(m, "طبقين", "طبق");
  m = put(m, "كوبين", "كوب");
  m = put(m, "كوبايتين", "كوب");
  m = put(m, "معلقتين", "معلقه");
  m = put(m, "قطعتين", "قطعه");
  m = put(m, "قطعتان", "قطعه");
  m = put(m, "حتتين", "قطعه");
  m = put(m, "شريحتين", "شريحه");
  m = put(m, "رغيفين", "رغيف");
  m = put(m, "ساندوتشين", "ساندوتش");
  m = put(m, "سندوتشين", "ساندوتش");
  m = put(m, "كيسين", "كيس");
  m = put(m, "علبتين", "علبه");
  m = put(m, "قرصين", "قرص");
  m = put(m, "حبتين", "حبه");
  m = put(m, "سيخين", "سيخ");
  m = put(m, "فنجانين", "فنجان");
  m = put(m, "صحنين", "طبق");
  m = put(m, "ملعقتين", "معلقه");
  m = put(m, "ملاعق", "معلقه");
  m = put(m, "كبايتين", "كوب");
  m = put(m, "كبايات", "كوب");
  m = put(m, "اكواب", "كوب");
  m = put(m, "اطباق", "طبق");
  m = put(m, "صحون", "طبق");
  m = put(m, "علب", "علبه");
  m = put(m, "اكياس", "كيس");
  m = put(m, "فناجين", "فنجان");
  m = put(m, "سندوتشات", "ساندوتش");
  m = put(m, "رغفان", "رغيف");
  return m;
}
```

```fn
function unit_grams(): map {
  let m = {};
  m = put(m, "طبق", 300);
  m = put(m, "صحن", 300);
  m = put(m, "كوب", 200);
  m = put(m, "كوبايه", 200);
  m = put(m, "معلقه", 15);
  m = put(m, "ملعقه", 15);
  m = put(m, "رغيف", 90);
  m = put(m, "قطعه", 100);
  m = put(m, "حته", 100);
  m = put(m, "حبه", 100);
  m = put(m, "شريحه", 120);
  m = put(m, "ساندوتش", 180);
  m = put(m, "سندوتش", 180);
  m = put(m, "كيس", 50);
  m = put(m, "علبه", 250);
  m = put(m, "قرص", 30);
  m = put(m, "سيخ", 80);
  m = put(m, "فنجان", 60);
  m = put(m, "حبات", 100);
  m = put(m, "قطع", 100);
  m = put(m, "ارغفه", 90);
  m = put(m, "ارغفة", 90);
  m = put(m, "بيضه", 55);
  m = put(m, "بيضتين", 55);
  m = put(m, "اكواب", 200);
  m = put(m, "اطباق", 300);
  m = put(m, "ملاعق", 15);
  m = put(m, "معالق", 15);
  m = put(m, "صدر", 200);
  m = put(m, "حصة", 150);
  m = put(m, "حصه", 150);
  m = put(m, "شويه", 75);
  m = put(m, "شوية", 75);
  m = put(m, "مغرفه", 30);
  m = put(m, "مغرفة", 30);
  m = put(m, "كبايه", 200);
  m = put(m, "كوباية", 200);
  m = put(m, "وراك", 170);
  m = put(m, "ورك", 170);
  m = put(m, "cup", 200);
  m = put(m, "plate", 300);
  m = put(m, "plates", 300);
  m = put(m, "bowl", 300);
  m = put(m, "piece", 100);
  m = put(m, "pieces", 100);
  m = put(m, "loaf", 90);
  m = put(m, "spoon", 15);
  m = put(m, "spoons", 15);
  m = put(m, "glass", 200);
  m = put(m, "kilo", 1000);
  m = put(m, "kilos", 1000);
  m = put(m, "kilogram", 1000);
  m = put(m, "kilograms", 1000);
  m = put(m, "gram", 1);
  m = put(m, "grams", 1);
  return m;
}
```

```fn
function group(u: string): string {
  let n = replace(replace(u, "ة", "ه"), "ى", "ي");
  if (n == "plate" or n == "plates" or n == "bowl" or n == "bowls") {
    return "طبق";
  }
  if (n == "cup" or n == "cups" or n == "glass" or n == "glasses") {
    return "كوب";
  }
  // كل كلمات القطعة عيلة واحدة: قطعة، حبة، بيضة، وقطع الإنجليزي.
  if (n == "piece" or n == "pieces" or n == "قطع" or n == "حبه" or n == "حبات" or n == "بيضه" or n == "بيضتين") {
    return "قطعه";
  }
  if (n == "spoon" or n == "spoons") {
    return "معلقه";
  }
  if (n == "loaf" or n == "loaves") {
    return "رغيف";
  }
  if (n == "اكواب") {
    return "كوب";
  }
  if (n == "اطباق") {
    return "طبق";
  }
  if (n == "ملاعق" or n == "معالق") {
    return "معلقه";
  }
  if (n == "ارغفه" or n == "ارغفة" or n == "رغفان") {
    return "رغيف";
  }
  if (n == "سندوتشات" or n == "ساندوتشات") {
    return "ساندوتش";
  }
  if (n == "شريحات" or n == "شرايح" or n == "شريح") {
    return "شريحه";
  }
  if (n == "اقراص") {
    return "قرص";
  }
  if (n == "اسياخ") {
    return "سيخ";
  }
  if (n == "فناجين") {
    return "فنجان";
  }
  if (n == "اكياس") {
    return "كيس";
  }
  if (n == "علب") {
    return "علبه";
  }
  if (n == "حتت") {
    return "قطعه";
  }
  if (len(n) > 4 and substr(n, len(n) - 2, 2) == "ات") {
    let stem = substr(n, 0, len(n) - 2);
    if (len(stem) >= 3) {
      return stem;
    }
  }
  if (n == "كوبايه" or n == "كوبين") {
    return "كوب";
  }
  if (n == "صحن") {
    return "طبق";
  }
  if (n == "حته" or n == "حتتين") {
    return "قطعه";
  }
  if (n == "حبه" or n == "واحده") {
    return "حبه";
  }
  if (n == "سندوتش") {
    return "ساندوتش";
  }
  if (n == "ملعقه") {
    return "معلقه";
  }
  if (n == "حصه") {
    return "حصه";
  }
  return n;
}
```

```fn
function fillers(): list {
  return ["اكلت", "كلت", "شربت", "فطرت", "اتغديت", "اتعشيت", "اخدت", "اخد", "و", "مع", "معايا", "بعدها", "وبعدها", "كمان", "تاني", "النهارده", "النهاردة", "امبارح", "امبارحه", "اول", "الصبح", "الضهر", "الظهر", "بالليل", "بليل", "بعد", "قبل", "شويه", "شوية", "حوالي", "تقريبا", "تقريباً", "علي", "على", "من", "في", "انا", "هو", "هي", "كان", "بقى", "بقي", "بس", "خلاص", "ياريت", "لو", "سمحت", "عايز", "عاوز", "اسجل", "سجل", "ليا", "لي", "كده", "كدا", "عشان", "الفطار", "فطار", "الغدا", "غدا", "الغداء", "العشا", "عشا", "العشاء", "سناك", "سناكس", "وجبه", "وجبة", "الوجبه", "الوجبة", "طبق", "طبقين", "صحن", "كوب", "كوبايه", "كوباية", "معلقه", "معلقة", "معلقتين", "رغيف", "رغيفين", "قطعه", "قطعة", "حته", "حتة", "حتتين", "حبه", "حبة", "حبتين", "شريحه", "شريحة", "شريحتين", "ساندوتش", "ساندوتشين", "سندوتش", "كيس", "كيسين", "علبه", "علبة", "علبتين", "قرص", "قرصين", "سيخ", "سيخين", "فنجان", "فنجانين", "جرام", "جرامات", "جم", "كيلو", "نص", "نصف", "ربع", "واحد", "اتنين", "تنين", "تلات", "تلاته", "ثلاثه", "اربع", "اربعه", "خمس", "خمسه", "ست", "سته", "سبع", "سبعه", "تمان", "تمانيه", "تسع", "تسعه", "عشر", "عشره", "حاجه", "حاجة", "اسمها", "اسمه", "دلوقتي", "دلوقت", "بعدين", "وبرضه", "برضه", "وكمان", "وبعد", "وعلي", "والحمد", "كمان_", "وبعدين", "تاني_", "ولا", "او", "أو", "بس_", "يعني", "زي", "كده_", "بس_", "خلاص_", "امس", "الحمد", "لله", "ربنا", "يا", "جميل", "تمام","i","ate","eat","had","have","and","with","the","some","of","for","plus","then","also","today","yesterday","morning","night","breakfast","lunch","dinner","my","just","only","about","around","at","in","on","piece","pieces","akalt","aklt","akltt","shrebt","shrbtt","ftrt","ftrtt","tghadit","t3shyit","akl","shrb"];
}
```

```fn
function is_filler(w: string): boolean {
  for f in fillers() {
    if (f == w) {
      return true;
    }
  }
  return false;
}
```

```fn
function bare(t: string): string {
  if (starts_with(t, "و") and len(t) > 2) {
    return substr(t, 1, len(t) - 1);
  }
  return t;
}
```

```fn
// مفتاح التصحيح: «فيكولا» و«الفيكولا» كلمة واحدة، وكذلك ة/ه وى/ي وأ/ا.
// من غير ده، تصحيح المستخدم بيضيع أول ما يعيد الكلمة بـ«ال».
function ckey(w: string): string {
  let t = lower(w);
  t = replace(t, "أ", "ا");
  t = replace(t, "إ", "ا");
  t = replace(t, "آ", "ا");
  t = replace(t, "ة", "ه");
  t = replace(t, "ى", "ي");
  t = replace(t, "ئ", "ي");
  t = replace(t, "ؤ", "و");
  t = replace(t, "ـ", "");
  if (starts_with(t, "ال") and len(t) > 4) {
    t = substr(t, 2, len(t) - 2);
  }
  if (starts_with(t, "و") and len(t) > 3) {
    t = substr(t, 1, len(t) - 1);
  }
  return t;
}
```

```fn
function tok_has(toks: list, word: string): boolean {
  for t in toks {
    if (bare(str(t)) == bare(word)) {
      return true;
    }
  }
  return false;
}
```

```fn
function has_any(toks: list, words: list): boolean {
  for w in words {
    if (tok_has(toks, w)) {
      return true;
    }
  }
  return false;
}
```

```fn
function numeric(w: string): float {
  let t = bare(w);
  let nw = num_words();
  if (has(nw, t)) {
    return float_or(str(get(nw, t)), -1);
  }
  return float_or(t, -1);
}
```

```fn
function quantity(toks: list, from: number, to: number): map {
  let out = {};
  out = put(out, "qty", 0.0 - 1.0);
  out = put(out, "unit", "");
  let dual = duals();
  let ug = unit_grams();
  let i = from;
  while (i <= to and i < len(toks)) {
    let t = bare(str(at(toks, i)));
    if (has(dual, t)) {
      let u = str(get(dual, t));
      out = put(out, "unit", u);
      if (float_or(str(get(out, "qty")), -1) < 0.0) {
        out = put(out, "qty", 2.0);
      }
    } else if (has(ug, t)) {
      out = put(out, "unit", t);
    } else if (t == "جرام" or t == "جرامات" or t == "جم" or t == "جرامات.") {
      out = put(out, "unit", "جرام");
    } else if (t == "شويه" or t == "شوية") {
      out = put(out, "unit", "شويه");
      if (float_or(str(get(out, "qty")), -1) < 0.0) {
        out = put(out, "qty", 1.0);
      }
    } else if (t == "kilo" or t == "kilos" or t == "kilogram" or t == "kilograms") {
      out = put(out, "unit", "كيلو");
    } else if (t == "gram" or t == "grams") {
      out = put(out, "unit", "جرام");
    } else if (t == "كيلو" or t == "كيلوجرام" or t == "كيلوغرام") {
      out = put(out, "unit", "كيلو");
    } else {
      let n = numeric(t);
      if (n >= 0.0 and float_or(str(get(out, "qty")), -1) < 0.0) {
        out = put(out, "qty", n);
      }
    }
    i = i + 1;
  }
  return out;
}
```

```fn
function round2(x: float): float {
  let scaled = x * 100.0;
  let whole = float(int(scaled + 0.5));
  return whole / 100.0;
}
```

```fn
function is_count_unit(u: string): boolean {
  let g = group(u);
  for c in ["حبه", "قطعه", "رغيف", "شريحه", "قرص", "سيخ", "فنجان", "ساندوتش", "كوب", "طبق", "كيس", "علبه", "معلقه", "حصه"] {
    if (g == c) {
      return true;
    }
  }
  return false;
}
```

```fn
// كلمات الأواني العربي اللي هي نفس وحدة الصنف بالظبط (كوباية = كوب)،
// عشان «٢ كوباية شاي بلبن» تفضل حصتين من الصنف مش تحويل بالجرامات.
function unit_key(u: string): string {
  let n = replace(replace(u, "ة", "ه"), "ى", "ي");
  if (n == "كوبايه" or n == "كباية" or n == "كبايه") {
    return "كوب";
  }
  if (n == "صحن") {
    return "طبق";
  }
  // الإملاءين بتوع المعلقة موجودين في الجدول، فبنوحّدهم قبل المقارنة.
  if (n == "معلقه" or n == "ملعقه") {
    return "ملعقه";
  }
  return n;
}
```

```fn
function portions(item_unit: string, item_grams: number, q: map): map {
  let out = {};
  let iu = unit_key(item_unit);
  let qty = float_or(str(get(q, "qty")), -1);
  let unit = str(get(q, "unit"));
  let g = item_grams;
  if (g < 1) {
    g = 150;
  }
  let assumed = false;
  if (qty < 0.0) {
    qty = 1.0;
    assumed = true;
  }
  let p = qty;
  let how = "حصة";
  // «ربع بطة»: ربع هنا وحدة الصنف نفسه، مش كسر من الحصة.
  if (len(unit) == 0 and group(iu) == "ربع" and qty == 0.25) {
    p = 1.0;
    how = "وحدة";
  }
  if (unit == "شويه") {
    p = 75.0 / float(g);
    how = "شويه";
    assumed = true;
  } else if (unit == "جرام") {
    p = qty / float(g);
    how = "جرام";
  } else if (unit == "كيلو") {
    p = qty * 1000.0 / float(g);
    how = "كيلو";
  } else if (len(unit) > 0) {
    let ug = unit_grams();
    let base = 150;
    if (has(ug, unit)) {
      base = int_or(str(get(ug, unit)), 150);
    }
    let fam = group(unit_key(unit));
    if (fam == group(iu)) {
      // كلمة وعاء أو قطعة من عيلة وحدة الصنف نفسه: الحساب بوحدة الصنف زي العربي
      // بالظبط، ووزن الإناء العام (plate ٣٠٠، bowl ٣٠٠، spoon ١٥، حبة ١٠٠) بيتساب.
      // «حتة» عيلتها لوحدها، فبتفضل على الـ١٠٠ جم المكتوبة ليها.
      p = qty;
      how = "وحدة";
    } else {
      p = qty * float(base) / float(g);
      how = "تحويل";
    }
  }
  // النسبة المضبوطة قبل التقريب: الجرامات والسعرات بتتحسب منها، والتقريب
  // بيتأجل لآخر خطوة. لو قربنا هنا، «٢٠٠ جرام» على حصة ١٩٩ جم تطلع ٢٠١.
  out = put(out, "pexact", p);
  out = put(out, "portions", round2(p));
  out = put(out, "assumed", assumed);
  out = put(out, "how", how);
  return out;
}
```

```fn
function meal_of(toks: list, hour: number): string {
  if (has_any(toks, ["فطار", "الفطار", "فطرت", "الصبح", "صبح", "ريوق"])) {
    return "فطار";
  }
  if (has_any(toks, ["غدا", "الغدا", "الغداء", "اتغديت", "الضهر", "الظهر", "ضهر"])) {
    return "غدا";
  }
  if (has_any(toks, ["عشا", "العشا", "العشاء", "اتعشيت", "بالليل", "بليل", "الليل"])) {
    return "عشا";
  }
  if (has_any(toks, ["سناك", "سناكس", "بين"])) {
    return "سناك";
  }
  if (hour < 11) {
    return "فطار";
  }
  if (hour < 16) {
    return "غدا";
  }
  if (hour < 23) {
    return "عشا";
  }
  return "سناك";
}
```

```fn
function day_of(toks: list, today: string): string {
  if (has_any(toks, ["اول", "قبل"])) {
    if (tok_has(toks, "امبارح")) {
      return datear_day_minus(today, 2);
    }
  }
  if (has_any(toks, ["امبارح", "امبارحه", "امس"])) {
    return datear_day_minus(today, 1);
  }
  return today;
}
```

```fn
function datear_day_minus(iso: string, n: number): string {
  let t = time.parse(iso + "T12:00:00Z");
  let ms = float_or(str(unwrap_or(t, 0.0)), 0.0);
  if (ms == 0.0) {
    return iso;
  }
  return time.date(time.add_days(int(ms), 0 - n));
}
```

```fn
function intent_of(toks: list, match_count: number): string {
  if (has_any(toks, ["مسحت", "امسح", "مسح", "شيل", "الغيه", "الغي", "احذف", "حذف", "كنسل", "الغاء"])) {
    return "remove";
  }
  if (has_any(toks, ["ماكلتش", "مشربتش", "مسجلتش", "فطرتش", "اتغديتش", "اتعشيتش"])) {
    return "negate";
  }
  if (tok_has(toks, "مش")) {
    if (has_any(toks, ["اكلت", "كلت", "شربت", "هسجل", "هحسب", "عايز", "عاوز"])) {
      return "negate";
    }
  }
  if (match_count == 0) {
    if (has_any(toks, ["فاضل", "فاضلي", "كام", "باقي", "عامله", "عامل", "ايه", "اخبار", "سجلت", "ملخص"])) {
      return "query";
    }
    return "unknown";
  }
  return "add";
}
```

```fn
function is_unit_word(w: string): boolean {
  let t = bare(w);
  let dual = duals();
  let ug = unit_grams();
  if (has(dual, t) or has(ug, t)) {
    return true;
  }
  if (t == "جرام" or t == "جرامات" or t == "جم" or t == "كيلو" or t == "كيلوجرام" or t == "كيلوغرام") {
    return true;
  }
  if (numeric(t) >= 0.0) {
    return true;
  }
  return false;
}
```

```fn
function by_start(xs: list): list {
  let out = [];
  let used = {};
  while (len(out) < len(xs)) {
    let bi = 0 - 1;
    let bs = 999999;
    let i = 0;
    while (i < len(xs)) {
      if (not has(used, str(i))) {
        let st = int_or(str(get(at(xs, i), "start")), 0);
        if (st < bs) {
          bs = st;
          bi = i;
        }
      }
      i = i + 1;
    }
    if (bi < 0) {
      return out;
    }
    used = put(used, str(bi), true);
    push(out, at(xs, bi));
  }
  return out;
}
```

```fn
function mod_costs(): map {
  let m = {};
  m = put(m, "جبنه", 80);
  m = put(m, "لحمه", 150);
  m = put(m, "بشاميل", 120);
  m = put(m, "شاميل", 120);
  m = put(m, "سمنه", 90);
  m = put(m, "زيت", 120);
  m = put(m, "سكر", 50);
  m = put(m, "عسل", 60);
  m = put(m, "كريمه", 100);
  return m;
}
```

```fn
function mod_name(b: string): string {
  let n = {};
  n = put(n, "جبنه", "جبنة");
  n = put(n, "لحمه", "لحمة");
  n = put(n, "بشاميل", "بشاميل");
  n = put(n, "شاميل", "شاميل");
  n = put(n, "سمنه", "سمنة");
  n = put(n, "زيت", "زيت");
  n = put(n, "سكر", "سكر");
  n = put(n, "عسل", "عسل");
  n = put(n, "كريمه", "كريمة");
  return str(get(n, b));
}
```

```fn
function mod_base(w: string): string {
  let t = bare(w);
  let c = mod_costs();
  if (has(c, t)) {
    return t;
  }
  for pre in ["بال", "ب"] {
    if (starts_with(t, pre) and len(t) > len(pre) + 1) {
      let cut = substr(t, len(pre), len(t) - len(pre));
      if (has(c, cut)) {
        return cut;
      }
    }
  }
  return "";
}
```

```fn
function is_mod_cue(w: string): boolean {
  if (w == "زياده") {
    return true;
  }
  if (w == "زيادة") {
    return true;
  }
  return false;
}
```

```fn
function mods_between(toks: list, from: number, to: number): map {
  let out = {};
  let idxs = [];
  let add = 0;
  let label = "";
  let end = to;
  if (end > len(toks)) {
    end = len(toks);
  }
  let j = from;
  while (j < end) {
    if (j + 2 < len(toks) and str(at(toks, j)) == "من" and str(at(toks, j + 1)) == "غير") {
      let bneg = mod_base(str(at(toks, j + 2)));
      if (len(bneg) > 0) {
        add = add - int_or(str(get(mod_costs(), bneg)), 0);
        if (len(label) > 0) {
          label = label + " + ";
        }
        label = label + "من غير " + mod_name(bneg);
        push(idxs, j);
        push(idxs, j + 1);
        push(idxs, j + 2);
        j = j + 3;
      } else {
        j = j + 1;
      }
    } else {
      let b = mod_base(str(at(toks, j)));
      if (len(b) > 0) {
        add = add + int_or(str(get(mod_costs(), b)), 0);
        if (len(label) > 0) {
          label = label + " + ";
        }
        label = label + mod_name(b);
        push(idxs, j);
        j = j + 1;
      } else {
        if (is_mod_cue(str(at(toks, j)))) {
          push(idxs, j);
        }
        j = j + 1;
      }
    }
  }
  out = put(out, "add", add);
  out = put(out, "label", label);
  out = put(out, "idx", idxs);
  return out;
}
```

```fn
function method_stems(): list {
  return ["مسلوق", "مشوي", "مقلي", "بانيه", "بالبقسماط", "بالفرن", "طاجن", "صينيه", "مطبوخ", "محمر", "فحم"];
}
```

```fn
function method_in(name: string): string {
  for st in method_stems() {
    if (contains(name, st)) {
      return st;
    }
  }
  return "";
}
```

```fn
function method_given(toks: list): boolean {
  for t in toks {
    let w = str(t);
    for st in method_stems() {
      if (contains(w, st)) {
        return true;
      }
    }
    for en in ["grill", "fried", "fry", "boil", "bake", "roast", "steam", "raw", "smoked"] {
      if (contains(w, en)) {
        return true;
      }
    }
  }
  return false;
}
```

```fn
function base_of(name: string): string {
  let parts = split(name, " ");
  let out = [];
  let i = 0;
  while (i < len(parts)) {
    let p = str(at(parts, i));
    if (len(method_in(p)) == 0) {
      push(out, p);
    }
    i = i + 1;
  }
  return join(out, " ");
}
```

```fn
function parse(text: string, toks: list, matches: list, corrections: map, today: string, hour: number): map {
  let out = {};
  let items = [];
  let covered = {};
  let prev_end = 0;
  let ordered = by_start(matches);
  let idx = 0;
  while (idx < len(ordered)) {
    let m = at(ordered, idx);
    let next_start = 999999;
    if (idx + 1 < len(ordered)) {
      next_start = int_or(str(get(at(ordered, idx + 1), "start")), 999999);
    }
    let start = int_or(str(get(m, "start")), 0);
    let ln = int_or(str(get(m, "len")), 1);
    let i = start;
    while (i < start + ln) {
      covered = put(covered, str(i), true);
      i = i + 1;
    }
    let from = start - 4;
    if (from < prev_end) {
      from = prev_end;
    }
    if (from < 0) {
      from = 0;
    }
    prev_end = start + ln;
    let to = start + ln + 2;
    if (to > len(toks) - 1) {
      to = len(toks) - 1;
    }
    if (to >= next_start) {
      to = next_start - 1;
    }
    let p = start + ln;
    while (p <= to) {
      if (is_unit_word(str(at(toks, p))) and p + 1 == next_start) {
        to = p - 1;
        p = to + 1;
      } else {
        p = p + 1;
      }
    }
    let q = quantity(toks, from, start - 1);
    let q2 = quantity(toks, start + ln, to);
    if (float_or(str(get(q, "qty")), -1) < 0.0 and float_or(str(get(q2, "qty")), -1) >= 0.0) {
      q = put(q, "qty", float_or(str(get(q2, "qty")), -1));
    }
    if (len(str(get(q, "unit"))) == 0 and len(str(get(q2, "unit"))) > 0) {
      q = put(q, "unit", str(get(q2, "unit")));
    }
    // «ساندوتشين فول»: كلمة العدّ بقت جوّه اسم الصنف، فبنقراها من جواه
    if (float_or(str(get(q, "qty")), -1) < 0.0) {
      let q3 = quantity(toks, start, start + ln - 1);
      if (float_or(str(get(q3, "qty")), -1) > 1.0) {
        q = put(q, "qty", float_or(str(get(q3, "qty")), 1.0));
        if (len(str(get(q, "unit"))) == 0) {
          q = put(q, "unit", str(get(q3, "unit")));
        }
      }
    }
    let mo = mods_between(toks, start + ln, next_start);
    let modadd = int_or(str(get(mo, "add")), 0);
    let mo_idx = get(mo, "idx");
    if (type_of(mo_idx) == "list") {
      for mx in mo_idx {
        covered = put(covered, str(mx), true);
      }
    }
    let pr = portions(str(get(m, "unit")), int_or(str(get(m, "grams")), 150), q);
    let kcal = int(float(int_or(str(get(m, "kcal")), 0)) * float_or(str(get(pr, "pexact")), 1) + 0.5) + modadd;
    if (kcal < 0) {
      kcal = 0;
    }
    let it = {};
    it = put(it, "name", str(get(m, "name")));
    it = put(it, "unit", str(get(m, "unit")));
    it = put(it, "unit_kcal", int_or(str(get(m, "kcal")), 0));
    let gbase = int_or(str(get(m, "grams")), 150);
    it = put(it, "portion_grams", gbase);
    it = put(it, "grams", int(float_or(str(get(pr, "pexact")), 1) * float(gbase) + 0.5));
    it = put(it, "portions", float_or(str(get(pr, "portions")), 1));
    it = put(it, "assumed", get(pr, "assumed"));
    it = put(it, "how", str(get(pr, "how")));
    it = put(it, "src", str(unwrap_or(get(m, "src"), "")));
    it = put(it, "sid", str(unwrap_or(get(m, "sid"), "")));
    it = put(it, "kcal", kcal);
    it = put(it, "conf", int_or(str(get(m, "conf")), 100));
    let inm = str(get(m, "name"));
    let mst = method_in(inm);
    if (len(mst) > 0 and not method_given(toks)) {
      it = put(it, "method_assumed", mst);
      it = put(it, "base", base_of(inm));
    }
    if (modadd != 0) {
      it = put(it, "add_kcal", modadd);
      it = put(it, "add_label", str(get(mo, "label")));
    }
    push(items, it);
    idx = idx + 1;
  }
  let unknown = [];
  let i = 0;
  while (i < len(toks)) {
    let w = str(at(toks, i));
    if (not has(covered, str(i))) {
      if (len(w) >= 3 and not is_filler(w) and not is_filler(bare(w)) and not is_unit_word(w) and not is_unit_word(bare(w))) {
        push(unknown, w);
      }
    }
    i = i + 1;
  }
  out = put(out, "text", text);
  out = put(out, "intent", intent_of(toks, len(matches)));
  out = put(out, "day", day_of(toks, today));
  out = put(out, "meal", meal_of(toks, hour));
  out = put(out, "items", items);
  out = put(out, "unknown", unknown);
  out = put(out, "tokens", toks);
  return out;
}
```

```fn
function apply_corrections(toks: list, matches: list, corrections: map): list {
  let out = [];
  let used = {};
  for key in keys(corrections) {
    let kw = split(key, " ");
    let i = 0;
    while (i + len(kw) <= len(toks)) {
      let ok = true;
      let j = 0;
      while (j < len(kw)) {
        if (ckey(str(at(toks, i + j))) != ckey(str(at(kw, j)))) {
          ok = false;
        }
        j = j + 1;
      }
      if (ok) {
        let c = get(corrections, key);
        let m = {};
        m = put(m, "name", str(get(c, "name")));
        m = put(m, "unit", str(get(c, "unit")));
        m = put(m, "kcal", int_or(str(get(c, "kcal")), 0));
        m = put(m, "grams", int_or(str(get(c, "grams")), 150));
        m = put(m, "start", i);
        m = put(m, "len", len(kw));
        m = put(m, "score", 999);
        // الرقم ده المستخدم كتبه بنفسه، فلازم يبان إنه من عنده مش من الجدول.
        if int_or(str(get(c, "own")), 0) == 1 {
          m = put(m, "src", "من عندك");
        }
        push(out, m);
        let k = i;
        while (k < i + len(kw)) {
          used = put(used, str(k), true);
          k = k + 1;
        }
        i = i + len(kw);
      } else {
        i = i + 1;
      }
    }
  }
  for m in matches {
    let st = int_or(str(get(m, "start")), 0);
    let ln = int_or(str(get(m, "len")), 1);
    let clash = false;
    let k = st;
    while (k < st + ln) {
      if (has(used, str(k))) {
        clash = true;
      }
      k = k + 1;
    }
    if (not clash) {
      push(out, m);
    }
  }
  return out;
}
```

```fn
function parse_with_corrections(text: string, toks: list, matches: list, corrections: map, today: string, hour: number): map {
  let combined = apply_corrections(toks, matches, corrections);
  return parse(text, toks, combined, corrections, today, hour);
}
```

## تقدير اللي مش في الجدول

الجدول هو مصدر كل رقم معروف. الكلمة اللي مش فيه مالهاش رقم موثّق، وسيبانها
من غير سطر معناه إن الجملة تترفض — وده اللي وقف المستخدم. فبنقدّرها بقاعدة
مكتوبة هنا، وبنعلّم الصنف `estimated: true` عشان الواجهة تقول إنه تقدير وتسمح
بتعديله بضغطة. القاعدة مقصودة تبقى متحفظة: تقدير أقل ولا رفض.

القياس اللي بيحكم: `tests/cases/unknown.json` — كل جملة فيه لازم تطلع سطر واحد
باسم وسعرات في المدى المعقول.

```fn
function guess_skip(): list {
  return ["دي", "ده", "دول", "شاريتها", "شاريته", "شاريت", "جبتها", "جبت", "اكلتها", "اكلته", "خدتها", "خدت", "طلبتها", "طلبت", "عملتها", "عملت", "اشتريت", "اشتريتها", "بقالي", "فيه", "فيها", "حاجة", "حاجه", "حاجات", "حوايج", "حاجه كده"];
}
```

```fn
function guess_piece_words(): list {
  return ["واحده", "واحدة", "حبه", "حبة", "حبتين", "قطعه", "قطعة", "قطعتين", "حته", "حتة", "شريحه", "شريحة", "ساندوتش", "سندوتش", "كيس", "علبه", "علبة", "قرص", "سيخ", "فنجان", "piece", "pieces", "one"];
}
```

```fn
function guess_sweet_words(): list {
  return ["حلويات", "حلو", "حلوى", "كيك", "جاتو", "جاتوه", "تورتة", "تورته", "بسكوت", "بسكويت", "شوكولاتة", "شوكولاته", "شكولاته", "كنافة", "كنافه", "بسبوسة", "بسبوسه", "بقلاوة", "بقلاوه", "دونات", "دونتس", "براوني", "براونى", "نوتيلا", "مهلبية", "مهلبيه", "آيس", "ايس", "كريم", "حلاوه", "حلاوة"];
}
```

```fn
function guess_drink_words(): list {
  return ["عصير", "مشروب", "مشروبات", "كولا", "بيبسي", "سفن", "قهوة", "قهوه", "شاي", "نسكافيه", "سحلب", "سموذي", "لاتيه", "كابتشينو", "مياه", "مية"];
}
```

```fn
// الفعل نفسه بيقول إن دي شربة: «شربت حاجة ساقعة» مش طبق.
function guess_drink_verbs(): list {
  return ["شربت", "شرب", "بشرب", "أشرب", "اشرب", "نشرب", "شربنا", "شربوا", "بشربها"];
}
```

```fn
function guess_has(toks: list, words: list): boolean {
  for t in toks {
    let w = str(t);
    let b = bare(w);
    for x in words {
      if (w == str(x) or b == str(x)) {
        return true;
      }
    }
  }
  return false;
}
```

```fn
function guess_name(unknown: list): string {
  let skip = guess_skip();
  let nums = num_words();
  let best = "";
  for u in unknown {
    let w = str(u);
    let drop = false;
    for s in skip {
      if (w == str(s)) {
        drop = true;
      }
    }
    if (has(nums, w) or is_filler(w) or is_unit_word(w)) {
      drop = true;
    }
    if (not drop and len(w) > len(best)) {
      best = w;
    }
  }
  if (len(best) == 0) {
    let i = 0;
    while (i < len(unknown)) {
      let w = str(at(unknown, i));
      if (len(w) > len(best) and not is_filler(w) and not has(nums, w)) {
        best = w;
      }
      i = i + 1;
    }
  }
  if (len(best) == 0) {
    return "أكل مش معروف";
  }
  return best;
}
```

```fn
function guess_qty(toks: list): float {
  let nums = num_words();
  let i = 0;
  while (i < len(toks)) {
    let w = str(at(toks, i));
    let b = bare(w);
    if (has(nums, w)) {
      return float_or(str(get(nums, w)), 1.0);
    }
    if (has(nums, b)) {
      return float_or(str(get(nums, b)), 1.0);
    }
    i = i + 1;
  }
  return 1.0;
}
```

```fn
// سؤال مش جملة أكل: «اكلت منين» مش وجبة. لو فيها كلمة سؤال، منقدّرش حاجة.
function guess_question(): list {
  return ["منين", "فين", "ازاي", "إزاي", "ليه", "امتى", "إمتى", "كام", "مين", "ايه", "إيه", "هل"];
}
```

```fn
function may_estimate(toks: list, unknown: list): boolean {
  if (len(unknown) == 0) {
    return false;
  }
  let qs = guess_question();
  for t in toks {
    let w = str(t);
    for q in qs {
      if (w == str(q)) {
        return false;
      }
    }
  }
  return true;
}
```

```fn
function estimate(toks: list, unknown: list): map {
  let name = guess_name(unknown);
  let qty = guess_qty(toks);
  let piece = guess_has(toks, guess_piece_words());
  let drink = guess_has(toks, guess_drink_words()) or guess_has(toks, guess_drink_verbs());
  let unit = "طبق";
  let grams = 250;
  let kcal = 300;
  if (drink) {
    // الشربة بتتقاس بكوب، والاسم لازم يبقى اسم شربة مش صفة زي «ساقعة».
    if (not guess_has([name], guess_drink_words())) {
      name = "مشروب";
    }
    unit = "كوب";
    grams = 250;
    kcal = 120;
  } else {
    if (guess_has([name], guess_sweet_words())) {
      if (piece) {
        unit = "قطعة";
        grams = 60;
        kcal = 230;
      } else {
        unit = "طبق";
        grams = 100;
        kcal = 380;
      }
    } else {
      if (piece) {
        unit = "حبة";
        grams = 60;
        kcal = 200;
      }
    }
  }
  let it = {};
  it = put(it, "name", name);
  it = put(it, "unit", unit);
  it = put(it, "unit_kcal", kcal);
  it = put(it, "portion_grams", grams);
  it = put(it, "portions", qty);
  it = put(it, "grams", int(qty * float(grams) + 0.5));
  it = put(it, "kcal", int(qty * float(kcal) + 0.5));
  it = put(it, "assumed", true);
  it = put(it, "how", "تقدير");
  it = put(it, "src", "تقدير");
  it = put(it, "sid", "");
  it = put(it, "conf", 0);
  it = put(it, "estimated", true);
  return it;
}
```
