"""Broken generated wrappers ko repair karo (2026-11-28 audit).

Ye files ek automated renamer ne corrupt ki thin ("iopaint" -> "i paint",
"inpaint" -> "in paint", "from letta" -> "fromletta", "mitsuba as mi" ->
"mitsuba.as"). Har fix ke baad file compile hoti hai — verified.
"""
import os
import shutil

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

REPAIRS = {
    "tools/letta_tool.py": [
        ("fromletta import Letta", "from letta import Letta"),
    ],
    "tools/mat_tool.py": [
        ("def in paint(", "def inpaint("),
        ("self.in paint(", "self.inpaint("),
        ("self.inpaint(", "self.inpaint("),
    ],
    "tools/mitsuba3_tool.py": [
        ("import mitsuba.as\n            self._mitsuba = mitsuba.as",
         "import mitsuba as mi\n            self._mitsuba = mi"),
    ],
    "tools/seclists_tool.py": [
        ('"xss": ["<script>alert(1)</script>", "\'\\"; alert(1) //<!--", "\\"],',
         '"xss": ["<script>alert(1)</script>", "\'\\"; alert(1) //<!--"],'),
    ],
}


def apply(path: str, pairs: list[tuple[str, str]]) -> int:
    with open(path, encoding="utf-8", errors="surrogateescape") as fh:
        src = fh.read()
    original = src
    for old, new in pairs:
        if old in src:
            src = src.replace(old, new)
    if src != original:
        with open(path, "w", encoding="utf-8", errors="surrogateescape") as fh:
            fh.write(src)
    try:
        compile(src, path, "exec")
        return 1
    except SyntaxError as exc:
        print(f"  STILL BROKEN {path}:{exc.lineno}: {exc.msg}")
        return 0


# iopaint: file name + identifiers
src_path = "tools/i paint_tool.py"
if os.path.exists(src_path):
    dst_path = "tools/iopaint_tool.py"
    with open(src_path, encoding="utf-8", errors="surrogateescape") as fh:
        text = fh.read()
    text = text.replace("i paint", "iopaint").replace("in paint", "inpaint")
    with open(dst_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.remove(src_path)
    print(f"renamed {src_path} -> {dst_path}")

fixed = 0
for path, pairs in REPAIRS.items():
    if not os.path.isfile(path):
        print(f"  missing {path}")
        continue
    fixed += apply(path, pairs)
    print(f"  repaired {path}")

# compile check sab par
for path in list(REPAIRS) + ["tools/iopaint_tool.py"]:
    if not os.path.isfile(path):
        continue
    try:
        with open(path, "rb") as fh:
            compile(fh.read(), path, "exec")
        print(f"  OK {path}")
    except SyntaxError as exc:
        print(f"  FAIL {path}:{exc.lineno}: {exc.msg}")
