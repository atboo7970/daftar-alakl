---
midad: "0.1"
module: datear
imports:
  - ./format.md
---

# التاريخ بالعربي

`time.date()` بترجع `2026-12-07`. هنا بنحوّلها لـ«٧ ديسمبر ٢٠٢٦»، وبنعرف اسم اليوم،
وبنرجع لورا عدد أيام، وبنعرف أول وآخر يوم في شهر.

الساعة في السيرفر UTC، والقاهرة +٢ (وفي الصيف +٣). عشان كده «النهارده» عند
المستخدم بتتحسب بإزاحة ثابتة، مش بساعة السيرفر — وإلا اليوم كان بيتقلب الساعة
١٢ بالليل UTC، يعني ٢ الفجر عندنا.

```fn
function offset_ms(): number {
  return 2 * 3600000;
}
```

```fn
function now_local_ms(): number {
  return time.now() + offset_ms();
}
```

```fn
function today(): string {
  return time.date(now_local_ms());
}
```

```fn
function hour_now(): number {
  let ms = now_local_ms();
  let day_start = idiv(ms, 86400000) * 86400000;
  return int(idiv(ms - day_start, 3600000));
}
```

```fn
function date_ar(iso: string): string {
  let parts = split(iso, "-");
  if (len(parts) < 3) {
    return iso;
  }
  let m = int_or(str(at(parts, 1)), 1);
  if (m < 1 or m > 12) {
    m = 1;
  }
  return format.digits_ar(str(int_or(str(at(parts, 2)), 1))) + " " + month_name(m) + " " + format.digits_ar(str(at(parts, 0)));
}
```

```fn
function month_name(m: number): string {
  let months = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"];
  if (m < 1 or m > 12) {
    return "";
  }
  return str(at(months, m - 1));
}
```

```fn
function weekday_ar(iso: string): string {
  let names = ["الأحد", "الاتنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"];
  let t = time.parse(iso + "T12:00:00Z");
  let secs = int(float_or(str(unwrap_or(t, 0.0)), 0.0));
  if (secs == 0) {
    return "";
  }
  let w = (idiv(secs, 86400000) + 4) % 7;
  if (w < 0) {
    w = w + 7;
  }
  return str(at(names, w));
}
```

```fn
function day_minus(iso: string, n: number): string {
  let t = time.parse(iso + "T12:00:00Z");
  let secs = float_or(str(unwrap_or(t, 0.0)), 0.0);
  if (secs == 0.0) {
    return iso;
  }
  return time.date(time.add_days(int(secs), 0 - n));
}
```

```fn
function short(iso: string): string {
  let parts = split(iso, "-");
  if (len(parts) < 3) {
    return iso;
  }
  return format.digits_ar(str(at(parts, 2))) + "/" + format.digits_ar(str(at(parts, 1)));
}
```

```fn
function day_num(iso: string): number {
  let parts = split(iso, "-");
  if (len(parts) < 3) {
    return 0;
  }
  return int_or(str(at(parts, 2)), 0);
}
```

```fn
function month_key(iso: string): string {
  if (len(iso) < 7) {
    return iso;
  }
  return substr(iso, 0, 7);
}
```

```fn
function month_label(key: string): string {
  let parts = split(key, "-");
  if (len(parts) < 2) {
    return key;
  }
  return month_name(int_or(str(at(parts, 1)), 1)) + " " + format.digits_ar(str(at(parts, 0)));
}
```

```fn
function leap(y: number): boolean {
  if (y % 400 == 0) {
    return true;
  }
  if (y % 100 == 0) {
    return false;
  }
  return y % 4 == 0;
}
```

```fn
function days_in_month(y: number, m: number): number {
  let lens = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (m < 1 or m > 12) {
    return 30;
  }
  if (m == 2 and leap(y)) {
    return 29;
  }
  return int(at(lens, m - 1));
}
```

```fn
function month_days(key: string): number {
  let parts = split(key, "-");
  if (len(parts) < 2) {
    return 30;
  }
  return days_in_month(int_or(str(at(parts, 0)), 2026), int_or(str(at(parts, 1)), 1));
}
```

```fn
function prev_month(key: string): string {
  let parts = split(key, "-");
  if (len(parts) < 2) {
    return key;
  }
  let y = int_or(str(at(parts, 0)), 2026);
  let m = int_or(str(at(parts, 1)), 1) - 1;
  if (m < 1) {
    m = 12;
    y = y - 1;
  }
  let ms = str(m);
  if (m < 10) {
    ms = "0" + ms;
  }
  return str(y) + "-" + ms;
}
```

```fn
function next_month(key: string): string {
  let parts = split(key, "-");
  if (len(parts) < 2) {
    return key;
  }
  let y = int_or(str(at(parts, 0)), 2026);
  let m = int_or(str(at(parts, 1)), 1) + 1;
  if (m > 12) {
    m = 1;
    y = y + 1;
  }
  let ms = str(m);
  if (m < 10) {
    ms = "0" + ms;
  }
  return str(y) + "-" + ms;
}
```

```fn
function day_iso(key: string, d: number): string {
  let ds = str(d);
  if (d < 10) {
    ds = "0" + ds;
  }
  return key + "-" + ds;
}
```

```fn
function meal_now(): string {
  let h = hour_now();
  if (h < 11) {
    return "فطار";
  }
  if (h < 16) {
    return "غدا";
  }
  if (h < 23) {
    return "عشا";
  }
  return "سناك";
}
```
