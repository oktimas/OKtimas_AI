"""OKTIMAS ENV FIX - LangChain/LangGraph stack ko cp315 par chala do (bina MSVC).

Masla (2026-12-03/04):
    langgraph 1.2.19  -> langchain-core >= 1.4.7  -> langsmith -> zstandard >= 0.23
    zstandard ka cp315 binary wheel maujood nahi hai, source build ko MSVC
    C++ Build Tools chahiye (~2-4 GB download + admin + disk) - C: par sirf
    ~2 GB khali tha, is liye poora langgraph stack tha hi nahi.

Hal:
    CPython 3.14+ me Zstandard standard library me hai (PEP 784,
    ``compression.zstd``).  ``tools/zstd_shim`` ek pure-Python ``zstandard``
    wheel banata hai jo usi par chalta hai - compiler ki zaroorat nahi, disk
    par ~5 KB.  Uske baad modern langchain stack (core 1.9.0 + langchain 1.4.7
    + langgraph 1.2.19 + langchain-openai 1.8.6) normally install ho jata hai.

Usage:
    python scripts/env_fix_langchain.py            # check only (default)
    python scripts/env_fix_langchain.py --apply    # build shim + install pins
    python scripts/env_fix_langchain.py --check --json out.json

Exit codes:
    0 = stack theek hai (ya --apply ke baad theek ho gaya)
    1 = kuch missing/mismatch - upar ki lines par wajah likhi hai
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

#: Verified pins (measured 2026-12-04).  Keep in sync with requirements.lock.txt.
PINS = {
    "langchain-core": "1.9.0",
    "langchain": "1.4.7",
    "langchain-openai": "1.8.6",
    "langchain-anthropic": "1.8.0",
    "langgraph": "1.2.19",
}

#: ``langgraph`` khud yeh minimum maangta hai - is se neeche stack toot jata hai.
MIN_LANGCHAIN_CORE = "1.4.7"
MIN_ZSTANDARD = "0.23"

WHEEL_NAME = "zstandard-0.25.0-py3-none-any.whl"


def _version(package: str) -> str | None:
    import importlib.metadata as metadata

    try:
        return metadata.version(package)
    except metadata.PackageNotFoundError:
        return None


def _satisfies(installed: str | None, minimum: str) -> bool:
    if installed is None:
        return False
    from packaging.version import Version

    return Version(installed) >= Version(minimum)


def check() -> dict:
    """Return a report dict: {package: {installed, expected, ok}}."""
    from packaging.version import Version

    report: dict[str, dict] = {}
    for package, expected in PINS.items():
        installed = _version(package)
        ok = False
        if installed is not None:
            ok = installed == expected or Version(installed) >= Version(expected)
        report[package] = {"installed": installed, "expected": expected, "ok": ok}

    zstd = _version("zstandard")
    report["zstandard"] = {
        "installed": zstd,
        "expected": f">={MIN_ZSTANDARD} (pure-python shim)",
        "ok": _satisfies(zstd, MIN_ZSTANDARD),
    }

    core = _version("langchain-core")
    report["langchain-core>=langgraph"] = {
        "installed": core,
        "expected": f">={MIN_LANGCHAIN_CORE}",
        "ok": _satisfies(core, MIN_LANGCHAIN_CORE),
    }

    # Behavioural proof, not just metadata.
    behaviours: dict[str, dict] = {}

    try:
        from compression import zstd as stdlib_zstd

        blob = stdlib_zstd.compress(b"oktimas-env-probe" * 64)
        behaviours["compression.zstd"] = {
            "ok": stdlib_zstd.decompress(blob) == b"oktimas-env-probe" * 64,
            "detail": f"stdlib roundtrip ({len(blob)} bytes)",
        }
    except Exception as exc:  # pragma: no cover - older Python
        behaviours["compression.zstd"] = {"ok": False, "detail": repr(exc)}

    try:
        from langgraph.checkpoint.serde.jsonplus import LC_REVIVER  # noqa: F401
        from langgraph.graph import StateGraph  # noqa: F401

        behaviours["langgraph_sdk"] = {"ok": True, "detail": "StateGraph + LC_REVIVER importable"}
    except Exception as exc:
        behaviours["langgraph_sdk"] = {"ok": False, "detail": f"{type(exc).__name__}: {exc}"}

    try:
        from langchain.agents import create_agent  # noqa: F401

        behaviours["langchain_agents"] = {"ok": True, "detail": "create_agent importable"}
    except Exception as exc:
        behaviours["langchain_agents"] = {"ok": False, "detail": f"{type(exc).__name__}: {exc}"}

    report["_behaviour"] = behaviours
    version_ok = all(entry.get("ok") for name, entry in report.items() if not name.startswith("_"))
    behaviour_ok = all(entry.get("ok") for entry in behaviours.values())
    report["_ok"] = bool(version_ok and behaviour_ok)
    return report


def _run(cmd: list[str]) -> int:
    print("  $ " + " ".join(cmd))
    return subprocess.call(cmd, cwd=BASE)


def apply_fix() -> int:
    """Build the zstandard shim wheel and install the modern stack."""
    wheel_dir = os.path.join(BASE, "dist")
    print("[1/3] zstandard shim wheel build...")
    rc = _run([sys.executable, os.path.join("vendor", "zstd_shim", "build_wheel.py"), "--out", wheel_dir])
    if rc != 0:
        print("  shim wheel build FAILED")
        return rc

    wheel = os.path.join(wheel_dir, WHEEL_NAME)
    if not os.path.exists(wheel):
        print(f"  expected wheel missing: {wheel}")
        return 1

    print("[2/3] zstandard shim install...")
    rc = _run([sys.executable, "-m", "pip", "install", "--no-index", wheel])
    if rc != 0:
        print("  shim install FAILED")
        return rc

    print("[3/3] langchain stack install (verified pins)...")
    specs = [f"{package}=={version}" for package, version in PINS.items() if package != "langgraph"]
    rc = _run([sys.executable, "-m", "pip", "install", "--upgrade", *specs])
    if rc != 0:
        print("  stack install FAILED")
        return rc
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="shim build + pins install karo")
    parser.add_argument("--check", action="store_true", help="sirf check karo (default)")
    parser.add_argument("--json", help="report JSON file me likho")
    args = parser.parse_args(argv)

    if args.apply:
        rc = apply_fix()
        if rc != 0:
            return rc

    report = check()
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)

    print()
    print("=== LANGCHAIN ENV REPORT (cp315 / Windows) ===")
    for package, row in report.items():
        if package.startswith("_"):
            continue
        mark = "OK  " if row["ok"] else "FAIL"
        print(f"[{mark}] {package:26s} installed={str(row['installed']):22s} need={row['expected']}")
    for name, row in report["_behaviour"].items():
        mark = "OK  " if row["ok"] else "FAIL"
        print(f"[{mark}] {name:26s} {row['detail']}")

    if report["_ok"]:
        print("VERDICT: stack READY (langgraph + langchain live, no MSVC needed)")
        return 0
    print("VERDICT: stack NOT ready - 'python scripts/env_fix_langchain.py --apply' chalao")
    return 1


if __name__ == "__main__":
    sys.exit(main())
