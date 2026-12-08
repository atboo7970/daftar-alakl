#!/usr/bin/env python3
"""نسخ shared/: التحقق والمزامنة.

shared/ هي النسخة الأم لـ format.md و datear.md و auth.md.
مداد مفيهوش package manager، فالخدمة اللي محتاجة وحدة منهم بتحمل نسخة في
lib/shared/ لازم تكون بايت-بايت زي الأصل.

  python3 scripts/shared.py check   # يطبع الفرق، ويرجّع 1 لو فيه نسخة ناقصة أو مختلفة أو زيادة
  python3 scripts/shared.py sync    # ينسخ من shared/ لكل خدمة بتستورد الوحدة

القاعدة اللي بيفرضها: مفيش نسخة بتتعدل في lib/shared/، والتعديل بيبدأ من shared/.
"""
import hashlib
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
SERVICES = ROOT / "services"
IMPORT = re.compile(r"^\s*-\s*(?:\./lib/shared|\.\./shared)/([A-Za-z0-9_.-]+\.md)\s*$", re.M)


def used_modules(service: Path) -> set:
    """الوحدات المشتركة اللي الخدمة بتستوردها فعلاً، من أي ملف جواها."""
    used = set()
    for md in service.rglob("*.md"):
        used.update(IMPORT.findall(md.read_text(encoding="utf-8")))
    return used


def digest(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def check() -> int:
    problems = []
    for service in sorted(p for p in SERVICES.iterdir() if p.is_dir()):
        used = used_modules(service)
        copy_dir = service / "lib" / "shared"
        present = {p.name for p in copy_dir.glob("*.md")} if copy_dir.is_dir() else set()
        for name in sorted(used - present):
            problems.append("%s: بيستورد %s ومش موجود في lib/shared/" % (service.name, name))
        for name in sorted(present - used):
            problems.append("%s: lib/shared/%s موجود ومش مستورد (نسخة ميتة)" % (service.name, name))
        for name in sorted(present & used):
            src = SHARED / name
            if not src.exists():
                problems.append("%s: lib/shared/%s مالوش أصل في shared/" % (service.name, name))
            elif digest(src) != digest(copy_dir / name):
                problems.append("%s: lib/shared/%s مختلف عن shared/%s" % (service.name, name, name))
    if problems:
        for p in problems:
            print("✗", p)
        print("شغّل: python3 scripts/shared.py sync")
        return 1
    print("✓ نسخ shared/ مطابقة، ومفيش نسخة زيادة")
    return 0


def sync() -> int:
    for service in sorted(p for p in SERVICES.iterdir() if p.is_dir()):
        used = used_modules(service)
        copy_dir = service / "lib" / "shared"
        if used:
            copy_dir.mkdir(parents=True, exist_ok=True)
        for name in sorted(used):
            src = SHARED / name
            if not src.exists():
                print("✗ %s: مفيش shared/%s" % (service.name, name))
                return 1
            shutil.copyfile(src, copy_dir / name)
            print("→ %s/lib/shared/%s" % (service.name, name))
        if copy_dir.is_dir():
            for extra in sorted(set(p.name for p in copy_dir.glob("*.md")) - used):
                (copy_dir / extra).unlink()
                print("✗ شيلت %s/lib/shared/%s (مش مستورد)" % (service.name, extra))
    return check()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        sys.exit(check())
    if cmd == "sync":
        sys.exit(sync())
    print("usage: python3 scripts/shared.py [check|sync]")
    sys.exit(2)
