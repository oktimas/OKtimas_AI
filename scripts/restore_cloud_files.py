"""OneDrive cloud-only files ko LIVE copy se restore karo (agar wahan mojood hain).

Kyun: OneDrive provider band hai, 18 files padhi nahi ja sakti. LIVE copy
(D:\\OKTIMAS_LIVE) me kuch wahi modules mojood hain — unse restore karo.
Har restore ke baad compile verify; jo na mile unki list.
"""
from __future__ import annotations

import json
import os
import shutil
import sys

WS = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"
LIVE = r"D:\OKTIMAS_LIVE"

raw = json.load(open(os.path.join(WS, "logs", "audit_2026-11-28", "hydrate.json"),
                     encoding="utf-8"))
targets = [x["file"] for x in raw["failed"]]

restored, missing = [], []
for rel in targets:
    src = os.path.join(LIVE, rel)
    dst = os.path.join(WS, rel)
    if not os.path.isfile(src):
        missing.append(rel)
        continue
    try:
        with open(src, "rb") as fh:
            data = fh.read()
        if not data or not any(data):
            missing.append(rel + " (live file empty)")
            continue
        with open(dst, "wb") as fh:
            fh.write(data)
        compile(data, dst, "exec")
        restored.append(rel)
    except SyntaxError as exc:
        # copy ho gaya magar syntax kharab — wapas nahi, report
        restored.append(rel + f" (SYNTAX {exc.lineno})")
    except OSError as exc:
        missing.append(f"{rel} ({type(exc).__name__})")

print(f"restored {len(restored)}/{len(targets)}")
for r in restored:
    print("  +", r)
print(f"not available: {len(missing)}")
for m in missing:
    print("  -", m)
json.dump({"restored": restored, "missing": missing},
          open(os.path.join(WS, "logs", "audit_2026-11-28", "restore_from_live.json"),
               "w", encoding="utf-8"), indent=1)
