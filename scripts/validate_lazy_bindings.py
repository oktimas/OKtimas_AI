# -*- coding: utf-8 -*-
"""Validate every lazily bound name in tool_registry.py exists in its module.

Read-only. Ye woh safety check hai jo lazy conversion ke baad zaroori hai:
`lazy_bind("brain.X", ("a","b"))` tab hi theek hai jab module me a aur b asal
me mojood hon.
"""
import importlib
import re
import sys

sys.path.insert(0, ".")

SRC = open("brain/tool_registry.py", encoding="utf-8").read()
PAT = re.compile(r"""lazy_bind\(\s*['"](brain\.[\w.]+)['"]\s*,\s*\(([^)]*)\)""")

pairs = []
for m in PAT.finditer(SRC):
    mod = m.group(1)
    names = [n.strip().strip("'\"") for n in m.group(2).split(",") if n.strip()]
    pairs.append((mod, names))

total_names = sum(len(n) for _, n in pairs)
print("lazy_bind groups: %d | names: %d" % (len(pairs), total_names))

missing_mod = []
bad = []
seen = set()
for mod, names in pairs:
    if mod not in seen:
        seen.add(mod)
        try:
            importlib.import_module(mod)
        except Exception as exc:  # noqa: BLE001
            missing_mod.append((mod, str(exc)[:70]))
    try:
        m = importlib.import_module(mod)
    except Exception:  # noqa: BLE001
        continue
    for n in names:
        if not hasattr(m, n):
            bad.append((mod, n))

print("modules that failed to import: %d %s" % (len(missing_mod), missing_mod[:3]))
print("names missing inside their module: %d %s" % (len(bad), bad[:10]))
sys.exit(0 if not bad and not missing_mod else 1)
