---
midad: "0.1"
module: main
imports:
  - ./lib/shared/format.md
  - ./lib/domain/food.md
permissions:
  listen: ["127.0.0.1:8811"]
---

# خدمة الجدول (catalog)

الخدمة الوحيدة اللي بتملك جدول الأكل: ٢٧٣ أكلة مصرية بالسعرات والجرامات
والأسماء البديلة. مفيش داتا مستخدمين هنا، ومفيش كتابة أصلاً — الخدمة دي للقراءة
بس، فلو وقعت مفيش حاجة بتضيع.

اللي بتقدمه:
- `/match` — بتاخد جملة وترجّع الأكلات اللي فيها بمواضعها في الجملة. دي اللي
  المحلّل بيستخدمها.
- `/search` — بحث عادي للواجهة (لو حب يكتب اسم أكلة ويختار).
- `/item` — أكلة واحدة بالاسم.
- `/health` — للمراقبة.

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
function body_text(req: map, k: string): string {
  let b = get(req, "body");
  if (type_of(b) != "map") {
    return "";
  }
  return str(unwrap_or(get(b, k), ""));
}
```

```route:GET /health
return respond(200, {"ok": true, "service": "catalog", "items": len(food.table())});
```

```route:GET /search
let term = q(req, "q");
let limit = int_or(q(req, "limit"), 6);
if (limit < 1) {
  limit = 6;
}
if (limit > 30) {
  limit = 30;
}
return respond(200, {"q": term, "items": food.search(term, limit)});
```

```route:POST /search
let term2 = body_text(req, "q");
let limit2 = int_or(body_text(req, "limit"), 6);
if (limit2 < 1) {
  limit2 = 6;
}
if (limit2 > 30) {
  limit2 = 30;
}
return respond(200, {"q": term2, "items": food.search(term2, limit2)});
```

```route:POST /variants
let term3 = body_text(req, "q");
let lim3 = int_or(body_text(req, "limit"), 8);
if (lim3 < 1) {
  lim3 = 8;
}
if (lim3 > 20) {
  lim3 = 20;
}
return respond(200, {"q": term3, "items": food.variants(term3, lim3)});
```

```route:GET /item
let name = q(req, "name");
let found = food.item(name);
if (len(keys(found)) == 0) {
  return respond(404, {"error": "مش موجود", "name": name});
}
found = put(found, "per_100g", int_or(str(get(found, "p100")), 0));
found = put(found, "portion_g", int_or(str(get(found, "g")), 150));
found = put(found, "source", str(get(found, "src")));
found = put(found, "source_id", str(get(found, "sid")));
found = put(found, "confidence", str(get(found, "conf")));
return respond(200, found);
```

```route:POST /item
let nm = body_text(req, "name");
let found2 = food.item(nm);
if (len(keys(found2)) == 0) {
  return respond(404, {"error": "مش موجود", "name": nm});
}
found2 = put(found2, "per_100g", int_or(str(get(found2, "p100")), 0));
found2 = put(found2, "portion_g", int_or(str(get(found2, "g")), 150));
found2 = put(found2, "source", str(get(found2, "src")));
found2 = put(found2, "source_id", str(get(found2, "sid")));
found2 = put(found2, "confidence", str(get(found2, "conf")));
return respond(200, found2);
```

```route:POST /match
let text = body_text(req, "text");
let toks = food.tokens(text);
let found = food.find(toks);
let out = [];
for m in found {
  let r = {};
  r = put(r, "name", str(get(m, "name")));
  r = put(r, "unit", str(get(m, "unit")));
  r = put(r, "kcal", int_or(str(get(m, "kcal")), 0));
  r = put(r, "grams", int_or(str(get(m, "grams")), 150));
  r = put(r, "start", int_or(str(get(m, "start")), 0));
  r = put(r, "len", int_or(str(get(m, "len")), 1));
  r = put(r, "score", int_or(str(get(m, "score")), 0));
  r = put(r, "conf", int_or(str(get(m, "conf")), 100));
  r = put(r, "src", str(unwrap_or(get(m, "src"), "")));
  r = put(r, "sid", str(unwrap_or(get(m, "sid"), "")));
  // علامة «قريب مش متأكد» لازم تعدّي للمحلّل، وإلا بتتحوّل لسطر مسجّل.
  r = put(r, "near", int_or(str(unwrap_or(get(m, "near"), 0)), 0));
  push(out, r);
}
return respond(200, {"text": text, "tokens": toks, "matches": out});
```

```route:GET /table
return respond(200, {"items": food.table()});
```
