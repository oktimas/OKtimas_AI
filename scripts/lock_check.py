"""OKTIMAS LOCK CHECK — kya `requirements.lock.txt` sach bolta hai?

Lock file ka matlab: "is machine par yehi versions verified hain". Agar koi
package upgrade ho jaye aur lock update na ho, to lock jhoot bolta hai aur
reproducible install ka claim khatam ho jata hai (pinned audit P1#9/P2#4).

Usage:
    python scripts/lock_check.py                 # drift report (exit 1 on drift)
    python scripts/lock_check.py --fix           # lock ko installed versions par re-pin
    python scripts/lock_check.py --json out.json

Notes:
    - Sirf woh packages check hote hain jo lock me MAUJOOD hain (curated list).
    - Missing package = drift "missing" (environment lock se kam hai).
    - Installed-but-not-in-lock packages ignore hote hain (dev extras ho sakte hain).
"""
from __future__ import annotations

import argparse
import importlib.metadata as metadata
import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCK = os.path.join(BASE, "requirements.lock.txt")
PIN_MARKER = "# Rebuild: python -m pip install -r requirements.lock.txt"


def _installed(name: str) -> str | None:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def read_pins(path: str = LOCK) -> tuple[list[str], dict[str, str], list[str]]:
    """Return (raw_lines, pins {name: version}, trailing_comment_block)."""
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    pins: dict[str, str] = {}
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "==" not in stripped:
            continue
        name, version = stripped.split("==", 1)
        pins[name.strip()] = version.strip()
    return lines, pins, []


def check(path: str = LOCK) -> dict:
    _lines, pins, _ = read_pins(path)
    ok, missing, mismatched = 0, [], []
    for name, expected in pins.items():
        got = _installed(name)
        if got is None:
            missing.append({"package": name, "locked": expected, "installed": None})
            continue
        if got == expected:
            ok += 1
        else:
            mismatched.append({"package": name, "locked": expected, "installed": got})
    return {
        "lock": path,
        "pins": len(pins),
        "matching": ok,
        "missing": missing,
        "mismatched": mismatched,
        "ok": not missing and not mismatched,
    }


def fix(path: str = LOCK) -> dict:
    """Re-pin every locked package to the version installed right now."""
    with open(path, "rb") as handle:
        text = handle.read().decode("utf-8")
    changed: list[tuple[str, str, str]] = []
    out_lines = []
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        body = line.rstrip("\r\n")
        newline = line[len(body):]
        if not stripped or stripped.startswith("#") or "==" not in stripped:
            out_lines.append(line)
            continue
        name, expected = stripped.split("==", 1)
        name = name.strip()
        got = _installed(name)
        if got is None or got == expected.strip():
            out_lines.append(line)
            continue
        out_lines.append(f"{name}=={got}{newline}")
        changed.append((name, expected.strip(), got))
    if changed:
        text = "".join(out_lines)
        with open(path, "wb") as handle:
            handle.write(text.encode("utf-8"))
    return {"changed": changed, "count": len(changed)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fix", action="store_true", help="lock ko installed versions par re-pin karo")
    parser.add_argument("--json", help="report JSON file me likho")
    parser.add_argument("--path", default=LOCK, help="lock file path (default: requirements.lock.txt)")
    args = parser.parse_args(argv)

    if args.fix:
        result = fix(args.path)
        print(f"re-pinned {result['count']} package(s)")
        for name, old, new in result["changed"][:40]:
            print(f"  {name}: {old} -> {new}")

    report = check(args.path)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)

    print()
    print(f"=== LOCK CHECK ({os.path.relpath(report['lock'], BASE)}) ===")
    print(f"pins={report['pins']}  matching={report['matching']}  "
          f"missing={len(report['missing'])}  mismatched={len(report['mismatched'])}")
    for row in report["mismatched"][:20]:
        print(f"  DRIFT {row['package']}: locked={row['locked']} installed={row['installed']}")
    for row in report["missing"][:20]:
        print(f"  MISSING {row['package']}: locked={row['locked']} (not installed)")
    if report["ok"]:
        print("VERDICT: lock sach bolta hai (installed == pinned)")
        return 0
    print("VERDICT: LOCK DRIFT — `python scripts/lock_check.py --fix` chalao")
    return 1


if __name__ == "__main__":
    sys.exit(main())
