import json
import os
import shutil
import sys
import time

SRC = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"
DST = r"D:\OKTIMAS_LIVE"
SKIP_DIRS = {"__pycache__", ".pytest_cache"}
PLACEHOLDER = 0x400000

copied = 0
skipped_ph = []
errors = []
t0 = time.time()

for root, dirs, files in os.walk(SRC):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    rel = os.path.relpath(root, SRC)
    out = DST if rel == "." else os.path.join(DST, rel)
    os.makedirs(out, exist_ok=True)
    for f in files:
        s = os.path.join(root, f)
        relf = os.path.relpath(s, SRC)
        try:
            st = os.stat(s)
        except OSError as e:
            errors.append((relf, str(e)))
            continue
        if getattr(st, "st_file_attributes", 0) & PLACEHOLDER:
            skipped_ph.append(relf)
            continue
        try:
            shutil.copy2(s, os.path.join(out, f))
            copied += 1
        except OSError as e:
            errors.append((relf, str(e)))

report = {
    "source": SRC,
    "dest": DST,
    "copied": copied,
    "skipped_placeholders": len(skipped_ph),
    "errors": len(errors),
    "elapsed_sec": round(time.time() - t0, 1),
    "placeholder_list": skipped_ph,
    "error_list": errors,
}
with open(r"D:\oktimas_migrate_report.json", "w", encoding="utf-8") as fh:
    json.dump(report, fh, indent=1)
print(json.dumps({k: v for k, v in report.items()
                  if k not in ("placeholder_list", "error_list")}, indent=1))
