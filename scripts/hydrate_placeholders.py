"""OneDrive cloud-only / adhoore hydrate hue .py files ko poora padho (hydrate).

Kyun: 2026-11-28 par `brain/firefly_integration.py` aur `brain/actual_integration.py`
aadhe hydrate nikle — file mojood thi magar uske functions gayab. Isse registry
import transiently toota. Ye script:

  1. Har core .py ko POORA padhta hai (1 byte nahi — poora buffer, taake download trigger ho)
  2. Size stable hone tak retry karta hai (OneDrive hydrate race)
  3. Jo ab bhi adhoora ho, list karta hai

Usage:
    python scripts/hydrate_placeholders.py --full
    python scripts/hydrate_placeholders.py --full --json out.json
"""
from __future__ import annotations

import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

CORE_DIRS = ("brain", "tools", "api", "lib", "security", "monitoring",
             "communication", "retrieval", "reliability", "tests", "scripts", "benchmarks")
SKIP_DIRS = {"node_modules", "frontend", ".git", "__pycache__", "browser_profile",
             "vendor", "_vendor", ".tmp_test", "_archive", "skills"}
RETRIES = 3


def hydrate(path: str) -> tuple[bool, str]:
    """Poora file padho; size stable hone tak retry. (ok, error)"""
    last_err = ""
    for attempt in range(RETRIES):
        try:
            st1 = os.stat(path)
            with open(path, "rb") as fh:
                data = fh.read()
            st2 = os.stat(path)
            if len(data) == st2.st_size and st1.st_size == st2.st_size:
                return True, ""
            last_err = f"size mismatch: read={len(data)} stat_before={st1.st_size} stat_after={st2.st_size}"
        except OSError as exc:
            last_err = f"{type(exc).__name__}: {exc}"
        time.sleep(0.3 * (attempt + 1))
    return False, last_err


def main(argv: list[str]) -> int:
    report = {"checked": 0, "ok": 0, "failed": []}
    for root in CORE_DIRS:
        if not os.path.isdir(root):
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for f in files:
                if not f.endswith((".py", ".pyw")):
                    continue
                path = os.path.join(dirpath, f)
                report["checked"] += 1
                ok, err = hydrate(path)
                if ok:
                    report["ok"] += 1
                else:
                    report["failed"].append({"file": path, "error": err})

    print(f"checked={report['checked']} hydrated_ok={report['ok']} failed={len(report['failed'])}")
    for item in report["failed"][:20]:
        print(f"  ✗ {item['file']}: {item['error']}")
    if report["failed"]:
        print("\nHal: OneDrive chalao -> folder par right-click -> 'Always keep on this device'")
        print("     ya project ko OneDrive se bahar shift karo (e.g. D:\\OKtimas_AI)")
    if "--json" in argv:
        with open(argv[argv.index("--json") + 1], "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
    return 0 if not report["failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
