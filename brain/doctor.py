"""OKTIMAS Doctor — "agent theek hai ya nahi" ka ek hi sach.

Chalao:
    python -m brain.doctor              # fast health report (seconds)
    python -m brain.doctor --deep       # + poora registry import test (~1-2 min)
    python -m brain.doctor --json       # machine readable

Kya check karta hai:
  1. Python/runtime basics (version, platform, cwd, writable dirs)
  2. Registry import health — TOOLS count, kitne integrations unavailable
  3. Import failure ledger (brain/data/import_failures.json)
  4. OneDrive cloud-only (dehydrated) Python files — ye Windows par OSError
     [Errno 22] dete hain aur tools ko randomly todte hain
  5. Critical files (main.py, .env, brain/, tools/, tests/)
  6. --deep: har registry module ko asli import karke pass/fail

Exit code: 0 = sab theek, 1 = koi critical problem.
Ye module khud kabhi crash nahi karta — doctor ka kaam crash karna nahi,
sach batana hai.
"""
from __future__ import annotations

import json
import os
import platform
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)


def _check(name: str, ok: bool, detail: str = "", critical: bool = False) -> dict:
    return {"name": name, "ok": bool(ok), "detail": detail, "critical": critical}


def check_runtime() -> list[dict]:
    checks = [
        _check("python>=3.10", sys.version_info >= (3, 10),
               f"{platform.python_version()} ({sys.executable})", critical=True),
        _check("platform", True, f"{platform.system()} {platform.release()}"),
        _check("cwd", os.path.isdir(BASE), BASE),
    ]
    for rel in ("logs", "brain/data"):
        path = os.path.join(BASE, rel)
        writable = os.access(path, os.W_OK) if os.path.isdir(path) else False
        checks.append(_check(f"writable:{rel}", writable,
                             "exists" if writable else "missing/not writable"))
    return checks


def check_critical_files() -> list[dict]:
    required = ["main.py", "brain/tool_registry.py", "brain/safe_import.py", "config.py", ".env"]
    checks = []
    for rel in required:
        path = os.path.join(BASE, rel)
        checks.append(_check(f"file:{rel}", os.path.isfile(path), path, critical=(rel != ".env")))
    return checks


def check_body_dirs() -> list[dict]:
    checks = []
    for rel in ("brain", "tools", "tests"):
        path = os.path.join(BASE, rel)
        n = 0
        if os.path.isdir(path):
            try:
                n = sum(1 for _ in os.scandir(path))
            except OSError:
                n = -1
        checks.append(_check(f"dir:{rel}", n > 0, f"{n} entries", critical=True))
    return checks


CORE_DIRS = ("brain" + os.sep, "tools" + os.sep, "tests" + os.sep, "api" + os.sep,
             "lib" + os.sep, "security" + os.sep, "monitoring" + os.sep,
             "benchmarks" + os.sep, "main.py")


def _is_core(rel: str) -> bool:
    return any(rel.startswith(prefix) or rel == prefix.rstrip(os.sep) for prefix in CORE_DIRS)


def check_onedrive_placeholders(limit: int = 5000) -> list[dict]:
    """Windows par OneDrive cloud-only files detect karo (recall attributes).

    Sirf core dirs (brain/tools/tests...) critical hain — `repos/`, `github_research/`
    jaise research clones informational hain.
    """
    if platform.system() != "Windows":
        return [_check("onedrive", True, "not windows — skip")]
    attr_recall = 0x400000 | 0x40000  # RECALL_ON_DATA_ACCESS | RECALL_ON_OPEN
    core_cloud, other_cloud, scanned = [], [], 0
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in
                   ("node_modules", "frontend", ".git", "__pycache__", "browser_profile")]
        for fname in files:
            if not fname.endswith(".py"):
                continue
            scanned += 1
            if scanned > limit * 5:
                break
            full = os.path.join(root, fname)
            try:
                attrs = getattr(os.stat(full), "st_file_attributes", 0)
            except OSError:
                continue
            if attrs & attr_recall:
                rel = os.path.relpath(full, BASE)
                (core_cloud if _is_core(rel) else other_cloud).append(rel)
    detail = (f"{len(core_cloud)} core + {len(other_cloud)} other cloud-only of {scanned} .py"
              if (core_cloud or other_cloud) else f"{scanned} .py files hydrated")
    return [_check("onedrive_hydrated", not core_cloud, detail, critical=bool(core_cloud)),
            {"name": "onedrive_cloud_files", "ok": not core_cloud,
             "detail": core_cloud[:50] + other_cloud[:20], "critical": False}]


def check_import_ledger() -> list[dict]:
    path = os.path.join(BASE, "brain", "data", "import_failures.json")
    if not os.path.isfile(path):
        return [_check("import_ledger", True, "no failures recorded")]
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        entries = data if isinstance(data, list) else data.get("failures", [])
    except Exception as exc:
        return [_check("import_ledger", False, f"ledger unreadable: {exc}")]
    return [_check("import_ledger", True, f"{len(entries)} recorded import failure(s)"),
            {"name": "import_failures", "ok": True,
             "detail": [{"module": e.get("module"), "error": e.get("error")} for e in entries[-30:]],
             "critical": False}]


def check_registry(full: bool = False) -> list[dict]:
    """Registry import + TOOLS count. Import khud ~1-2 min le sakta hai."""
    start = time.perf_counter()
    try:
        from brain.tool_registry import TOOLS
    except BaseException as exc:  # noqa: BLE001
        return [_check("registry_import", False, f"{type(exc).__name__}: {exc}", critical=True)]
    elapsed = round(time.perf_counter() - start, 1)
    dups = len(TOOLS) - len({k for k in TOOLS})
    checks = [
        _check("registry_import", len(TOOLS) > 0, f"{len(TOOLS)} tools in {elapsed}s", critical=True),
        _check("registry_unique_names", dups == 0, f"{dups} duplicate name(s)"),
    ]
    try:
        from brain.safe_import import report_dict
        rep = report_dict()
        checks.append(_check(
            "registry_integrations",
            rep["failed_count"] == 0,
            f"{rep['healthy']}/{rep['checked']} healthy, {rep['failed_count']} unavailable",
        ))
    except Exception:
        pass
    return checks


def check_deep_registry() -> list[dict]:
    """Har registry module ko eagerly import karo — exact pass/fail.

    Note: `all_imports_in` use hota hai (function-level imports bhi), taake
    "0 unavailable" ka jhoot na ho — sirf module-level preload se wo chhup jate hain.
    """
    try:
        from brain.safe_import import all_imports_in
    except Exception as exc:
        return [_check("deep_registry", False, str(exc))]
    mods = all_imports_in(os.path.join(BASE, "brain", "tool_registry.py"))
    failed = []
    for mod in mods:
        try:
            __import__(mod)
        except KeyboardInterrupt:
            raise
        except BaseException as exc:  # noqa: BLE001
            failed.append({"module": mod, "error": f"{type(exc).__name__}: {exc}"})
    return [
        _check("deep_registry", not failed,
               f"{len(mods) - len(failed)}/{len(mods)} modules import clean"),
        {"name": "deep_registry_failures", "ok": not failed, "detail": failed, "critical": False},
    ]


def run(deep: bool = False) -> dict:
    checks: list[dict] = []
    for fn in (check_runtime, check_critical_files, check_body_dirs, check_onedrive_placeholders,
               check_import_ledger):
        try:
            checks.extend(fn())
        except Exception as exc:  # noqa: BLE001
            checks.append(_check(f"check:{fn.__name__}", False, f"{type(exc).__name__}: {exc}"))
    if deep:
        checks.extend(check_registry(full=True))
        checks.extend(check_deep_registry())
    critical_fail = [c for c in checks if c["critical"] and not c["ok"]]
    return {
        "ok": not critical_fail,
        "base": BASE,
        "checks": checks,
        "critical_failures": [c["name"] for c in critical_fail],
    }


def render(report: dict) -> str:
    lines = ["=" * 68, "OKTIMAS DOCTOR", "=" * 68]
    for c in report["checks"]:
        mark = "OK  " if c["ok"] else ("FAIL" if c["critical"] else "WARN")
        detail = c["detail"]
        if isinstance(detail, list):
            if not detail:
                continue
            detail = ""
        lines.append(f"[{mark}] {c['name']:<28} {detail}")
    for c in report["checks"]:
        if isinstance(c["detail"], list) and c["detail"]:
            lines.append(f"\n-- {c['name']} ({len(c['detail'])}) --")
            for item in c["detail"][:25]:
                if isinstance(item, dict):
                    lines.append(f"   {item.get('module')}: {item.get('error')}")
                else:
                    lines.append(f"   {item}")
    lines.append("-" * 68)
    lines.append("VERDICT: " + ("HEALTHY ✔" if report["ok"] else
                                "CRITICAL ISSUES: " + ", ".join(report["critical_failures"])))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    report = run(deep="--deep" in argv)
    if "--json" in argv:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
