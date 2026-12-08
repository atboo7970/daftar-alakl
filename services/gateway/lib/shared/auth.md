---
midad: "0.1"
module: auth
---

# الحساب وكلمة السر والجلسة

حاجة واحدة بس محتاجة سرية هنا: كلمة السر. بتتخزن مبصومة بـ PBKDF2-HMAC-SHA256
(٦٠٠ ألف لفة، وملح عشوائي لكل مستخدم)، فحتى لو حد فتح قاعدة البيانات مش هيقدر
يقراها. الجلسة كوكي عشوائي ٢٥٦ بت، والصف بتاعها في قاعدة البيانات هو اللي
بيقول مين صاحبه — يعني الخروج بيمسح الصف، والكوكي بعدها مش بيفتح حاجة.

```fn
function hash_password(password: string): string {
  return hash_password_with(password, 600000);
}
```

```fn
function hash_password_with(password: string, iterations: number): string {
  let salt = random.hex(16);
  let hash = crypto.pbkdf2_sha256(password, salt, iterations, 32);
  return "pbkdf2-sha256$" + str(iterations) + "$" + salt + "$" + hash;
}
```

```fn
function same(a: string, b: string): boolean {
  if (len(a) != len(b)) {
    return false;
  }
  let diff = 0;
  let i = 0;
  while (i < len(a)) {
    if (substr(a, i, 1) != substr(b, i, 1)) {
      diff = diff + 1;
    }
    i = i + 1;
  }
  return diff == 0;
}
```

```fn
function verify_password(password: string, stored: string): boolean {
  let parts = split(stored, "$");
  if (len(parts) != 4) {
    return false;
  }
  if (str(at(parts, 0)) != "pbkdf2-sha256") {
    return false;
  }
  let iterations = int_or(str(at(parts, 1)), 0);
  if (iterations < 1) {
    return false;
  }
  let salt = str(at(parts, 2));
  let want = str(at(parts, 3));
  let got = crypto.pbkdf2_sha256(password, salt, iterations, 32);
  return same(got, want);
}
```

```fn
function new_sid(): string {
  return random.hex(32);
}
```

```fn
function cookie_value(req: map, name: string): string {
  let headers = get(req, "headers");
  if (type_of(headers) != "map") {
    return "";
  }
  if (not has(headers, "cookie")) {
    return "";
  }
  let pairs = split(str(get(headers, "cookie")), ";");
  let i = 0;
  while (i < len(pairs)) {
    let bits = split(trim(at(pairs, i)), "=");
    if (len(bits) >= 2) {
      if (trim(at(bits, 0)) == name) {
        let j = 1;
        let value = "";
        while (j < len(bits)) {
          if (j > 1) {
            value = value + "=";
          }
          value = value + str(at(bits, j));
          j = j + 1;
        }
        return value;
      }
    }
    i = i + 1;
  }
  return "";
}
```

```fn
function set_cookie(name: string, value: string, max_age: number): string {
  let out = name + "=" + value + "; Path=/; HttpOnly; SameSite=Lax";
  if (max_age > 0) {
    out = out + "; Max-Age=" + str(max_age);
  }
  return out;
}
```

```fn
function clear_cookie(name: string): string {
  return name + "=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0";
}
```

```fn
function good_password(p: string): string {
  if (len(p) < 8) {
    return "كلمة السر لازم ٨ حروف على الأقل.";
  }
  if (len(p) > 200) {
    return "كلمة السر طويلة أوي.";
  }
  return "";
}
```

```fn
function good_username(u: string): string {
  if (len(trim(u)) < 3) {
    return "الاسم لازم ٣ حروف على الأقل.";
  }
  if (len(u) > 40) {
    return "الاسم طويل أوي.";
  }
  if (contains(u, " ")) {
    return "الاسم من غير مسافات.";
  }
  return "";
}
```
