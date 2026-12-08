---
midad: "0.1"
module: format
---

# الأرقام بالعربي

اللغة مفيش فيها تنسيق أرقام، فالتنسيق كله هنا مرة واحدة: أرقام هندية، فاصلة كل
تلات أرقام، وفاصلة عشرية عربية.

```fn
function digits_ar(s: string): string {
  let out = s;
  out = replace(out, "0", "٠");
  out = replace(out, "1", "١");
  out = replace(out, "2", "٢");
  out = replace(out, "3", "٣");
  out = replace(out, "4", "٤");
  out = replace(out, "5", "٥");
  out = replace(out, "6", "٦");
  out = replace(out, "7", "٧");
  out = replace(out, "8", "٨");
  out = replace(out, "9", "٩");
  return out;
}
```

```fn
function group(n: number): string {
  if (n < 0) {
    return "-" + group(0 - n);
  }
  let cs = chars(str(n));
  let out = "";
  let count = 0;
  let i = len(cs) - 1;
  while (i >= 0) {
    out = at(cs, i) + out;
    count = count + 1;
    if (count % 3 == 0 and i > 0) {
      out = "٬" + out;
    }
    i = i - 1;
  }
  return out;
}
```

```fn
function num(n: number): string {
  return digits_ar(group(n));
}

function pct(n: number): string {
  return digits_ar(str(n)) + "٪";
}
```
