---
midad: "0.1"
module: main
imports:
  - ./lib/format.md
  - ./lib/engine.md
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
function catalog_match(text: string): option {
  let payload = {};
  put(payload, "text", text);
  return http_post("http://127.0.0.1:8811/match", json.stringify(payload), "application/json");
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
  put(payload, "q", word);
  put(payload, "limit", 3);
  return http_post("http://127.0.0.1:8811/search", json.stringify(payload), "application/json");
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
  return respond(503, {"error": "خدمة الجدول مش شغالة.", "service": "catalog"});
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
let mm = get(parsed, "matches");
if (type_of(mm) == "list") {
  for m in mm {
    let one = {};
    put(one, "name", str(get(m, "name")));
    put(one, "unit", str(get(m, "unit")));
    put(one, "kcal", int_or(str(get(m, "kcal")), 0));
    put(one, "grams", int_or(str(get(m, "grams")), 150));
    put(one, "start", int_or(str(get(m, "start")), 0));
    put(one, "len", int_or(str(get(m, "len")), 1));
    put(one, "score", int_or(str(get(m, "score")), 0));
    put(one, "src", str(unwrap_or(get(m, "src"), "")));
    put(one, "sid", str(unwrap_or(get(m, "sid"), "")));
    push(matches, one);
  }
}
let corrections = corrections_of(req);
let result = engine.parse_with_corrections(text, toks, matches, corrections, today, hour);
let unknown = get(result, "unknown");
let asks = [];
if (type_of(unknown) == "list") {
  let asked = 0;
  for w in unknown {
    if (asked < 2) {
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
              put(o2, "name", str(get(it2, "n")));
              put(o2, "unit", str(get(it2, "u")));
              put(o2, "kcal", int_or(str(get(it2, "k")), 0));
              put(o2, "grams", int_or(str(get(it2, "g")), 150));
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
              put(o, "name", str(get(it, "n")));
              put(o, "unit", str(get(it, "u")));
              put(o, "kcal", int_or(str(get(it, "k")), 0));
              put(o, "grams", int_or(str(get(it, "g")), 150));
              push(opts, o);
            }
          }
        }
      }
      let ask = {};
      put(ask, "word", str(w));
      put(ask, "options", opts);
      push(asks, ask);
      asked = asked + 1;
    }
  }
}
put(result, "asks", asks);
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
  return respond(503, {"error": "خدمة الجدول مش شغالة.", "service": "catalog"});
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
