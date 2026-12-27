"""Check whether the flags of the heavy bridges are referenced outside their module.

Before turning an eager `_X_AVAILABLE` into a lazily-probed one, make sure no other
code (tests included) reads that attribute directly — otherwise the lazy change would
change observable behaviour for them.

Run: python scripts/check_bridge_flags.py
"""
from __future__ import annotations

import pathlib
import re

TARGETS = [
    "apache_kafka_integration",
    "kafka_integration",
    "prophet_integration",
    "prophet_2_integration",
    "pyarrow_integration",
    "pandas_integration",
    "pandas_2_integration",
    "safety_vault",
]

FLAG_RE = re.compile(r"^(_[A-Z0-9_]+_AVAILABLE)\s*=", re.M)

roots = [pathlib.Path("brain"), pathlib.Path("tests"), pathlib.Path("tools"),
         pathlib.Path("scripts")]
files: list[pathlib.Path] = []
for root in roots:
    files.extend(p for p in root.rglob("*.py") if "_archive" not in str(p))

for name in TARGETS:
    path = pathlib.Path("brain") / ("%s.py" % name)
    if not path.exists():
        print("%-28s MISSING" % name)
        continue
    text = path.read_text(encoding="utf-8", errors="replace")
    flags = sorted(set(FLAG_RE.findall(text)))
    outside = []
    for flag in flags:
        for other in files:
            if other.name == path.name and other.parent.name == "brain":
                continue
            try:
                body = other.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            if flag in body:
                outside.append("%s -> %s" % (flag, other))
    print("%-28s flags=%s | external refs=%d %s"
          % (name, flags, len(outside), outside[:2]))