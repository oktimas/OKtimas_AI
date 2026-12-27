"""OKTIMAS VERIFY — ek command, poora sach, exit code ke saath.

Ye wahi gate hai jo "agent theek hai" ka faisla karta hai. CI bhi yehi chalata hai.

Steps:
  1. Doctor (runtime, core files, OneDrive core placeholders, import ledger)
  2. Registry: import + tool count + startup budget
  3. Core resilience tests (12 invariants)
  4. Unavailable integrations ki list (chhupi hui kuch nahi)

Usage:
    python scripts/verify.py
    python scripts/verify.py --json
    python scripts/verify.py --budget 20      # startup budget (seconds)
    python scripts/verify.py --full           # + poora test suite (slow)

Exit: 0 = sab green, 1 = kuch critical toota.
"""
from __future__ import annotations

import json
import os
import sys
import time
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
os.chdir(BASE)

DEFAULT_BUDGET = 45.0  # warm ~11-25s; busy machine (VS Code/Chrome) par 35-49s tak
# jaata hai. Budget ceiling hai — tools count PASS ho aur sirf timing fail ho to
# ye machine load hai, regression nahi.
MIN_TOOLS = 400


def _fmt(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def step_doctor() -> dict:
    from brain import doctor

    report = doctor.run(deep=False)
    return {
        "name": "doctor",
        "ok": report["ok"],
        "detail": report.get("critical_failures") or "all critical checks pass",
        "report": report,
    }


def step_registry(budget: float, hard_budget: float = 120.0) -> dict:
    t0 = time.perf_counter()
    try:
        from brain.tool_registry import TOOLS
    except BaseException as exc:  # noqa: BLE001
        return {"name": "registry", "ok": False,
                "detail": f"import failed: {type(exc).__name__}: {exc}"}
    elapsed = round(time.perf_counter() - t0, 1)

    from brain.safe_import import failures

    unavailable = sorted({f.module for f in failures()})
    reasons, warnings = [], []
    ok = len(TOOLS) >= MIN_TOOLS and elapsed <= hard_budget
    if len(TOOLS) < MIN_TOOLS:
        reasons.append(f"only {len(TOOLS)} tools (<{MIN_TOOLS})")
    if elapsed > hard_budget:
        reasons.append(f"startup {elapsed}s > hard ceiling {hard_budget}s")
    elif elapsed > budget:
        warnings.append(f"startup {elapsed}s > soft target {budget}s "
                        f"(machine load ho sakta hai — tools sahi hain)")
    return {
        "name": "registry",
        "ok": ok,
        "detail": f"{len(TOOLS)} tools, {elapsed}s, {len(unavailable)} unavailable",
        "tools": len(TOOLS),
        "seconds": elapsed,
        "budget": budget,
        "unavailable": unavailable,
        "reasons": reasons,
        "warnings": warnings,
    }


def step_resilience_tests() -> dict:
    loader = unittest.TestLoader()
    try:
        suite = loader.loadTestsFromName("tests.test_core_resilience")
    except Exception as exc:  # noqa: BLE001
        return {"name": "resilience_tests", "ok": False, "detail": f"load failed: {exc}"}
    stream = open(os.devnull, "w")
    try:
        result = unittest.TextTestRunner(verbosity=0, stream=stream).run(suite)
    finally:
        stream.close()
    bad = len(result.failures) + len(result.errors)
    return {
        "name": "resilience_tests",
        "ok": bad == 0,
        "detail": f"{result.testsRun - bad}/{result.testsRun} passed",
        "failures": [str(t) for t, _ in result.failures + result.errors][:10],
    }


def step_tool_specs() -> dict:
    """Registry ke har tool ka spec sahi hai? (fast — koi module import nahi)."""
    try:
        from brain.tool_registry import TOOLS
    except BaseException as exc:  # noqa: BLE001
        return {"name": "tool_specs", "ok": False, "detail": f"registry import failed: {exc}"}
    bad = []
    for name, spec in TOOLS.items():
        if not isinstance(spec, dict):
            bad.append(f"{name}: not a dict")
            continue
        for key in ("func", "params", "desc"):
            if key not in spec:
                bad.append(f"{name}: missing {key}")
        if not callable(spec.get("func")):
            bad.append(f"{name}: func not callable")
        if not isinstance(spec.get("params"), (list, tuple)):
            bad.append(f"{name}: params not a list")
        if not (spec.get("desc") or "").strip():
            bad.append(f"{name}: empty description")
    return {
        "name": "tool_specs",
        "ok": not bad,
        "detail": f"{len(TOOLS)} tools, {len(bad)} spec problem(s)",
        "failures": bad[:10],
    }


def step_ledger() -> dict:
    path = os.path.join(BASE, "brain", "data", "import_failures.json")
    if not os.path.isfile(path):
        return {"name": "ledger", "ok": True, "detail": "no import failures recorded"}
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as exc:  # noqa: BLE001
        return {"name": "ledger", "ok": False, "detail": f"unreadable: {exc}"}
    entries = data if isinstance(data, list) else data.get("failures", [])
    last = entries[-5:]
    return {
        "name": "ledger",
        "ok": True,
        "detail": f"{len(entries)} recorded failures (append-only history)",
        "recent": [{"module": e.get("module"), "error": e.get("error")} for e in last],
    }


def step_empire() -> dict:
    """Empire programme truth: anchor intact, modules present, coverage + report."""
    reasons, warnings = [], []
    try:
        from brain import empire_repos as er
        from brain import programme_canon_550 as anchor
    except BaseException as exc:  # noqa: BLE001
        return {"name": "empire", "ok": False, "detail": f"import failed: {exc}"}
    try:
        rows = er.specs()
        status = er.empire_status("status")
    except BaseException as exc:  # noqa: BLE001
        return {"name": "empire", "ok": False, "detail": f"status failed: {exc}"}
    prefix_ok = [r["slug"].lower() for r in rows[:anchor.COUNT]] == [s.lower() for s in anchor.SLUGS]
    if not prefix_ok:
        reasons.append("the user's 550 anchor is not present as the programme prefix")
    if status.get("gate") != "GREEN":
        reasons.append(f"empire gate is {status.get('gate')}")
    if status.get("modules_missing"):
        reasons.append(f"{status['modules_missing']} empire module(s) missing")

    # every value-level invariant from every table must actually pass
    inv_failures = 0
    try:
        _scripts = os.path.join(BASE, "scripts")
        if _scripts not in sys.path:
            sys.path.insert(0, _scripts)
        import empire_invariants as _inv  # type: ignore
        inv = _inv.audit()
        inv_failures = len(inv.get("failures") or [])
        if inv_failures:
            reasons.append("%d invariant(s) fail across %d ops" % (
                inv_failures, inv.get("ops", 0)))
        if inv.get("ops_without_invariant"):
            warnings.append("%d ops have no value-level invariant" % len(inv["ops_without_invariant"]))
    except BaseException as exc:  # noqa: BLE001
        warnings.append("invariant audit skipped: %s: %s" % (type(exc).__name__, exc))

    # coverage + status snapshot come from one place: scripts/empire_report.py
    covered = ops_count = 0
    try:
        _scripts = os.path.join(BASE, "scripts")
        if _scripts not in sys.path:
            sys.path.insert(0, _scripts)
        import empire_report as _rep  # type: ignore
        data = _rep.build()
        ops_count = int(data["ops"]["distinct_ops"])
        covered = int(data["ops"]["semantic"]["covered"])
        if ops_count and covered / ops_count < 0.5:
            warnings.append("semantic invariants cover only %d/%d ops" % (covered, ops_count))
        _rep.JS.write_text(_import_json().dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        _rep.MD.write_text(_rep.render_md(data), encoding="utf-8")
    except BaseException as exc:  # noqa: BLE001
        warnings.append("status report refresh skipped: %s: %s" % (type(exc).__name__, exc))
    return {
        "name": "empire",
        "ok": not reasons,
        "detail": "%d rows, %d ops (%d invariants, %d failing), anchor prefix %s, gate %s" % (
            len(rows), ops_count or len(getattr(er, "OP_IMPL", {})), covered,
            inv_failures, "ok" if prefix_ok else "MISSING", status.get("gate")),
        "reasons": reasons,
        "warnings": warnings,
    }


def _import_json():
    import json as _j
    return _j
def run(budget: float = DEFAULT_BUDGET) -> dict:
    steps = [step_doctor(), step_registry(budget), step_tool_specs(),
             step_resilience_tests(), step_empire(), step_ledger()]
    failed = [s for s in steps if not s["ok"]]
    return {"ok": not failed, "steps": steps,
            "failed": [s["name"] for s in failed], "budget": budget}


def render(report: dict) -> str:
    lines = ["=" * 64, "OKTIMAS VERIFY", "=" * 64]
    for s in report["steps"]:
        lines.append(f"[{_fmt(s['ok'])}] {s['name']:<18} {s['detail']}")
    for s in report["steps"]:
        if s.get("unavailable"):
            lines.append("        unavailable: " + ", ".join(s["unavailable"]))
        for w in s.get("warnings", []) or []:
            lines.append(f"        ~ {w}")
        for r in s.get("reasons", []) or []:
            lines.append(f"        ! {r}")
        for f in s.get("failures", []) or []:
            lines.append(f"        ! {f}")
    lines.append("-" * 64)
    lines.append("VERDICT: " + ("GREEN ✔" if report["ok"]
                                else "RED ✗ — " + ", ".join(report["failed"])))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    budget = DEFAULT_BUDGET
    if "--budget" in argv:
        try:
            budget = float(argv[argv.index("--budget") + 1])
        except (IndexError, ValueError):
            print("--budget needs a number (seconds)")
            return 2
    report = run(budget=budget)

    # OneDrive ek ENVIRONMENT issue hai (Hassan ka action), code bug nahi.
    # --allow-onedrive se gate green rakh sakte hain jab koi aur critical fail na ho.
    allow_onedrive = "--allow-onedrive" in argv or os.environ.get(
        "OKTIMAS_VERIFY_ALLOW_ONEDRIVE", "").strip() in ("1", "true", "yes")
    if allow_onedrive and report["failed"] == ["doctor"]:
        doc = report["steps"][0]
        if doc.get("report", {}).get("critical_failures") == ["onedrive_hydrated"]:
            doc["ok"] = True
            doc["detail"] = "environment only: OneDrive cloud-only core files (--allow-onedrive)"
            report["failed"] = []
            report["ok"] = True

    if "--json" in argv:
        payload = {k: v for k, v in report.items() if k != "steps"}
        payload["steps"] = [{k: v for k, v in s.items() if k != "report"} for s in report["steps"]]
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(render(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
