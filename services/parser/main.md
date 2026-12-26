---
midad: "0.1"
module: main
imports:
  - ./lib/shared/format.md
  - ./lib/domain/engine.md
permissions:
  listen: ["127.0.0.1:8812"]
  net: ["http://127.0.0.1:8811"]
---

# خدمة الفهم (parser)

بتاخد جملة مصرية وترجّع قرار مفهوم: نية، وجبة، يوم، أكلات بكمياتها، واللي مش
فاهماه. الجدول مش هنا — الخدمة دي بتسأل خدمة الجدول (`catalog`) عبر HTTP.

لو خدمة الجدول واقعة، الخدمة دي بترجّع `503` بصراحة بدل ما تخمّن.

```fn
function body_text(req: map, k: string): string {
  let b = get(req, "body");
  if (type_of(b) != "map") {
    return "";
  }
  return str(unwrap_or(get(b, k), ""));
}
```

```fn
function q(req: map, k: string): string {
  let query = get(req, "query");
  if (type_of(query) != "map") {
    return "";
  }
  return trim(str(unwrap_or(get(query, k), "")));
}
```

```fn
// سطر قبل النداء على الجدول. اللغة مابتديش تحكم في سقف `http_post` (٣ وسايط بس)،
// والـruntime بيقطع النداء على ٢٠٠٠ مللي وبيرد ٥٠٠ من غير ما الكود يرجع له.
// فالسطر ده هو اللي بيفضل في اللوج بيقول: أي نداء كان شغال، وإيه سقفه، وإمتى بدأ.
function catalog_match(text: string): option {
  let payload = {};
  payload = put(payload, "text", text);
  let started = time.now();
  print("catalog /match: url=http://127.0.0.1:8811/match cap_ms=2000 started_ms=" + str(started) + " text_len=" + str(len(text)));
  let raw = http_post("http://127.0.0.1:8811/match", json.stringify(payload), "application/json");
  if (is_none(raw)) {
    print("catalog /match: no answer after " + str(time.now() - started) + "ms");
  }
  return raw;
}
```

```fn
function try_words(word: string): list {
  let out = [word];
  let w = word;
  for pre in ["بال", "وال", "ال", "و"] {
    if (starts_with(w, pre) and len(w) > len(pre) + 2) {
      let cut = substr(w, len(pre), len(w) - len(pre));
      let seen = false;
      for o in out {
        if (o == cut) {
          seen = true;
        }
      }
      if (not seen) {
        push(out, cut);
      }
    }
  }
  return out;
}
```

```fn
function catalog_search(word: string): option {
  let payload = {};
  payload = put(payload, "q", word);
  payload = put(payload, "limit", 3);
  return http_post("http://127.0.0.1:8811/search", json.stringify(payload), "application/json");
}
```

```fn
function catalog_search_lim(word: string, n: int): option {
  let payload = {};
  payload = put(payload, "q", word);
  payload = put(payload, "limit", n);
  return http_post("http://127.0.0.1:8811/variants", json.stringify(payload), "application/json");
}
```

```fn
function opt_of(name: string, unit: string, kcal: number, grams: number): map {
  let o = {};
  o = put(o, "name", name);
  o = put(o, "unit", unit);
  o = put(o, "kcal", kcal);
  o = put(o, "grams", grams);
  return o;
}
```

```fn
function catalog_items(word: string, n: int): list {
  let out = [];
  let raw = catalog_search_lim(word, n);
  if (not is_none(raw)) {
    let pj = json.parse(unwrap_or(raw, ""));
    if (type_of(pj) == "map") {
      let its = get(pj, "items");
      if (type_of(its) == "list") {
        for it in its {
          let nm = str(get(it, "n"));
          if (contains(nm, word)) {
            push(out, opt_of(nm, str(get(it, "u")), int_or(str(get(it, "k")), 0), int_or(str(get(it, "g")), 150)));
          }
        }
      }
    }
  }
  return out;
}
```

```fn
function catalog_kcal(name: string): number {
  let payload = {};
  payload = put(payload, "name", name);
  let raw = http_post("http://127.0.0.1:8811/item", json.stringify(payload), "application/json");
  if (is_none(raw)) {
    return 0;
  }
  let j = json.parse(unwrap_or(raw, ""));
  if (type_of(j) != "map") {
    return 0;
  }
  let k = get(j, "kcal");
  if (is_none(k)) {
    k = get(j, "k");
  }
  return int_or(str(unwrap_or(k, 0)), 0);
}
```

```fn
function oil_rows(): list {
  return ["رز أبيض", "مكرونة مسلوقة", "بطاطس مسلوقة", "كوسة"];
}
```

```fn
function has_fat_word(toks: list): boolean {
  for t in toks {
    let w = str(t);
    if (contains(w, "زيت") or contains(w, "سمنه") or contains(w, "سمنة")) {
      return true;
    }
  }
  return false;
}
```

```fn
function norm_key(w: string): string {
  let out = [];
  for ch in chars(w) {
    let c = str(ch);
    if (c == "أ" or c == "إ" or c == "آ") {
      c = "ا";
    }
    if (c == "ة") {
      c = "ه";
    }
    if (c == "ى") {
      c = "ي";
    }
    push(out, c);
  }
  return join(out, "");
}
```

```fn
function ask_of(word: string, q: string, opts: list): map {
  let a = {};
  a = put(a, "word", word);
  a = put(a, "q", q);
  a = put(a, "options", opts);
  return a;
}
```

```fn
function need_asks(result: map, toks: list): list {
  let out = [];
  let items = get(result, "items");
  if (type_of(items) != "list") {
    return out;
  }
  let done = false;
  for it in items {
    if (not done) {
      let mst = str(get(it, "method_assumed"));
      if (len(mst) > 0) {
        let base = str(get(it, "base"));
        let all = catalog_items(base, 20);
        let opts = [];
        for o in all {
          if (engine.base_of(str(get(o, "name"))) == base) {
            push(opts, o);
          }
        }
        let mn = 999999;
        let mx = 0;
        for o in opts {
          let k2 = int_or(str(get(o, "kcal")), 0);
          if (k2 < mn) {
            mn = k2;
          }
          if (k2 > mx) {
            mx = k2;
          }
        }
        if (len(opts) > 1 and (mx - mn) * 10 >= mn) {
          push(out, ask_of(norm_key(base), "«" + base + "» بأي طريقة؟ الطريقة بتغيّر الرقم.", opts));
          done = true;
        }
      }
    }
  }
  if (not done) {
    for t in toks {
      if (not done) {
        let w = str(t);
        if (w == "سمك") {
          let all2 = catalog_items(w, 20);
          let opts3 = [];
          for o in all2 {
            if (starts_with(str(get(o, "name")), w)) {
              push(opts3, o);
            }
          }
          let mn3 = 999999;
          let mx3 = 0;
          for o in opts3 {
            let k3 = int_or(str(get(o, "kcal")), 0);
            if (k3 < mn3) {
              mn3 = k3;
            }
            if (k3 > mx3) {
              mx3 = k3;
            }
          }
          if (len(opts3) > 1 and (mx3 - mn3) * 10 >= mn3) {
            push(out, ask_of(norm_key(w), "«سمك» إيه؟ النوع والطريقة بيغيّروا الرقم.", opts3));
            done = true;
          }
        }
      }
    }
  }
  if (not done) {
    if (not has_fat_word(toks)) {
      for it2 in items {
        if (not done) {
          let nm = str(get(it2, "name"));
          let k = int_or(str(get(it2, "kcal")), 0);
          let listed = false;
          for o in oil_rows() {
            if (nm == o) {
              listed = true;
            }
          }
          if (listed) {
            let fatk = catalog_kcal(nm + " بالزيت");
            if (fatk > k and (fatk - k) * 4 >= k) {
              let opts2 = [];
              push(opts2, opt_of(nm, str(get(it2, "unit")), k, int_or(str(get(it2, "grams")), 150)));
              push(opts2, opt_of(nm + " بالزيت", str(get(it2, "unit")), fatk, int_or(str(get(it2, "grams")), 150)));
              push(out, ask_of(norm_key(nm), "«" + nm + "» بالزيت ولا من غير؟", opts2));
              done = true;
            }
          }
        }
      }
    }
  }
  return out;
}
```

```fn
function is_corrected(w: string, corrections: map): boolean {
  for k in keys(corrections) {
    if engine.ckey(k) == engine.ckey(w) {
      return true;
    }
  }
  return false;
}
```

```fn
function corrections_of(req: map): map {
  let b = get(req, "body");
  if (type_of(b) != "map") {
    return {};
  }
  let c = get(b, "corrections");
  if (type_of(c) != "map") {
    return {};
  }
  return c;
}
```

```route:GET /health
let probe = http_get("http://127.0.0.1:8811/health");
let ok = false;
if (type_of(probe) == "option") {
  if (not is_null(probe)) {
    ok = true;
  }
}
return respond(200, {"ok": true, "service": "parser", "catalog": ok});
```

```fn
function is_modifier(w: string): boolean {
  let stop = ["دايت", "لايت", "ساقعة", "ساقعه", "ساقع", "كبير", "صغير", "حلو", "حلوة", "نص", "طبق", "كوب"];
  for s2 in stop {
    if s2 == w {
      return true;
    }
  }
  return false;
}
```

```fn
function form_word_in(toks: list): boolean {
  let forms = ["ساندوتش", "سندوتش", "عيش", "خبز", "رغيف", "توست"];
  for t in toks {
    for f in forms {
      if str(t) == f {
        return true;
      }
    }
  }
  return false;
}
```

```fn
function has_opt(opts: list, name: string): boolean {
  for o in opts {
    if str(get(o, "name")) == name {
      return true;
    }
  }
  return false;
}
```

```fn
function shares_token(name: string, toks: list): boolean {
  for t in toks {
    let w = str(t);
    if len(w) >= 3 and contains(name, w) {
      return true;
    }
  }
  return false;
}
```

```fn
function bread_like(unit: string, name: string): boolean {
  let words = ["ساندوتش", "سندوتش", "رغيف", "عيش", "خبز", "توست", "بيتزا", "برجر", "فطير"];
  for w in words {
    if unit == w {
      return true;
    }
    if contains(name, w) {
      return true;
    }
  }
  return false;
}
```

```route:POST /parse
let text = body_text(req, "text");
let today = body_text(req, "today");
let hour = int_or(body_text(req, "hour"), 12);
if (len(today) != 10) {
  today = time.date(time.now());
}
if (len(trim(text)) == 0) {
  return respond(400, {"error": "الجملة فاضية."});
}
let raw = catalog_match(text);
let body = unwrap_or(raw, "");
if (len(body) == 0) {
  return respond(503, {"error": "خدمة الجدول مش ردّت في الوقت (مشغولة أو واقعة). جرّب بعد لحظة.", "service": "catalog"});
}
let parsed = json.parse(body);
if (type_of(parsed) != "map") {
  return respond(502, {"error": "رد خدمة الجدول مش مفهوم."});
}
let toks = [];
let tm = get(parsed, "tokens");
if (type_of(tm) == "list") {
  for t in tm {
    push(toks, str(t));
  }
}
let matches = [];
// «قريب بس مش متأكد»: بيتحوّل لسؤال، مش لسطر مسجّل.
let nears = [];
let mm = get(parsed, "matches");
if (type_of(mm) == "list") {
  for m in mm {
    let one = {};
    one = put(one, "name", str(get(m, "name")));
    one = put(one, "unit", str(get(m, "unit")));
    one = put(one, "kcal", int_or(str(get(m, "kcal")), 0));
    one = put(one, "grams", int_or(str(get(m, "grams")), 150));
    one = put(one, "start", int_or(str(get(m, "start")), 0));
    one = put(one, "len", int_or(str(get(m, "len")), 1));
    one = put(one, "score", int_or(str(get(m, "score")), 0));
    one = put(one, "conf", int_or(str(get(m, "conf")), 100));
    one = put(one, "src", str(unwrap_or(get(m, "src"), "")));
    one = put(one, "sid", str(unwrap_or(get(m, "sid"), "")));
    // المطابقة لازم تستاهل: «ساندوتش تندوري» مش «اندومي».
    // لو الجملة فيها كلمة شكل (ساندوتش/عيش/خبز) والمرشح مالوش أي كلمة مشتركة
    // مع كلامه ومش من عيلة العيش، يبقى سؤال بالمرشح مش سطر غلط.
    let earned = true;
    if (form_word_in(toks)) {
      let nm4 = str(get(m, "name"));
      let un4 = str(get(m, "unit"));
      if (not bread_like(un4, nm4) and not shares_token(nm4, toks)) {
        earned = false;
      }
    }
    if (int_or(str(unwrap_or(get(m, "near"), 0)), 0) == 1 or not earned) {
      // القريب بيتعرض كسؤال بس، مش سطر مسجّل: التسجيل الغلط أغلى من سؤال.
      push(nears, one);
    } else {
      push(matches, one);
    }
  }
}
let corrections = corrections_of(req);
let result = engine.parse_with_corrections(text, toks, matches, corrections, today, hour);
// الجدول ما لقاش الأكلة خالص؟ منخترعش رقم. الأكلة المجهولة بتبقى سؤال،
// والتقدير بيفضل للأكل المعروف اللي الكمية بتاعته مش واضحة بس.
let did_estimate = false;
let unknown_dish = false;
let got_items = get(result, "items");
if (type_of(got_items) == "list" and len(got_items) == 0 and str(get(result, "intent")) == "unknown") {
  let unk0 = get(result, "unknown");
  if (type_of(unk0) == "list" and len(unk0) > 0 and engine.may_estimate(toks, unk0)) {
    unknown_dish = true;
  }
}
let unknown = get(result, "unknown");
let asks = [];
let asked = 0;
let needs = need_asks(result, toks);
if (type_of(needs) == "list") {
  for nk in needs {
    if (asked < 1) {
      push(asks, nk);
      asked = asked + 1;
    }
  }
}
// بنسأل عن الكلمة المجهولة بس لما الجملة ما طلعتش أي سطر.
// لو الجملة اتفهمت والباقي كلام زيادة (نص كيلو، طبق)، مفيش سؤال.
let logged_items = get(result, "items");
let nothing_logged = false;
if (type_of(logged_items) == "list" and len(logged_items) == 0) {
  nothing_logged = true;
}
if (type_of(unknown) == "list" and nothing_logged and (unknown_dish or not did_estimate)) {
  for w in unknown {
    // كلمة واحدة بس نسأل عنها، ومش صفة زي «دايت» أو «ساقعة».
    if (asked < 1 and not is_modifier(str(w))) {
      let opts = [];
      let found = catalog_search(str(w));
      for alt in try_words(str(w)) {
        if (len(opts) > 0) {
          continue;
        }
        let f2 = catalog_search(alt);
        if (is_none(f2)) {
          continue;
        }
        let fp2 = json.parse(unwrap_or(f2, ""));
        if (type_of(fp2) == "map") {
          let items2 = get(fp2, "items");
          if (type_of(items2) == "list") {
            for it2 in items2 {
              let o2 = {};
              o2 = put(o2, "name", str(get(it2, "n")));
              o2 = put(o2, "unit", str(get(it2, "u")));
              o2 = put(o2, "kcal", int_or(str(get(it2, "k")), 0));
              o2 = put(o2, "grams", int_or(str(get(it2, "g")), 150));
              push(opts, o2);
            }
          }
        }
      }
      let fb = unwrap_or(found, "");
      if (len(fb) > 0) {
        let fp = json.parse(fb);
        if (type_of(fp) == "map") {
          let items = get(fp, "items");
          if (type_of(items) == "list") {
            for it in items {
              let o = {};
              o = put(o, "name", str(get(it, "n")));
              o = put(o, "unit", str(get(it, "u")));
              o = put(o, "kcal", int_or(str(get(it, "k")), 0));
              o = put(o, "grams", int_or(str(get(it, "g")), 150));
              if (not has_opt(opts, str(get(it, "n"))) and len(opts) < 3) {
                push(opts, o);
              }
            }
          }
        }
      }
      // مفيش ولا مرشح في الجدول: برضه بنسأل، وبنسأله هو كام سعرة،
      // بدل ما نسجّل رقم من عندنا وهو مش عارف إنه مخترع.
      let ask = {};
      ask = put(ask, "word", str(w));
      ask = put(ask, "options", opts);
      if (len(opts) == 0 and len(nears) > 0) {
        continue;
      }
      if (len(opts) == 0) {
        ask = put(ask, "needs_kcal", true);
        ask = put(ask, "q", "«" + str(w) + "» مش في الجدول. هي إيه بالظبط، أو كام سعرة تقريبًا؟");
      }
      push(asks, ask);
      asked = asked + 1;
    }
  }
}
// سؤال من اللي قريب: «جوافيا» ← «جوافة؟»
for nm in nears {
  let nw = str(at(toks, int_or(str(get(nm, "start")), 0)));
  // الكلمة دي المستخدم صحّحها قبل كده؟ خلاص مفيش سؤال تاني عنها.
  // سؤال عن كلمة زيادة في جملة اتفهمت؟ دوشة. بنسأل بس لما مفيش سطر اتسجل.
  if (asked < 1 and nothing_logged and not is_corrected(nw, corrections)) {
    let one = [];
    let o = {};
    o = put(o, "name", str(get(nm, "name")));
    o = put(o, "unit", str(get(nm, "unit")));
    o = put(o, "kcal", int_or(str(get(nm, "kcal")), 0));
    o = put(o, "grams", int_or(str(get(nm, "grams")), 150));
    push(one, o);
    let ask = {};
    ask = put(ask, "word", nw);
    ask = put(ask, "options", one);
    ask = put(ask, "near", 1);
    push(asks, ask);
    asked = asked + 1;
  }
}
result = put(result, "asks", asks);
return respond(200, result);
```

```route:GET /parse
let text = q(req, "text");
let today = q(req, "today");
let hour = int_or(q(req, "hour"), 12);
if (len(today) != 10) {
  today = time.date(time.now());
}
let raw = catalog_match(text);
let body = unwrap_or(raw, "");
if (len(body) == 0) {
  return respond(503, {"error": "خدمة الجدول مش ردّت في الوقت (مشغولة أو واقعة). جرّب بعد لحظة.", "service": "catalog"});
}
let parsed = json.parse(body);
let toks = [];
let matches = [];
if (type_of(parsed) == "map") {
  let tm = get(parsed, "tokens");
  if (type_of(tm) == "list") {
    for t in tm {
      push(toks, str(t));
    }
  }
  let mm = get(parsed, "matches");
  if (type_of(mm) == "list") {
    for m in mm {
      push(matches, m);
    }
  }
}
let result = engine.parse(text, toks, matches, {}, today, hour);
return respond(200, result);
```
