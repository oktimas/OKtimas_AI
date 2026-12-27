r"""Cold-import boot profiler with an honest budget verdict.

Measuring in a fresh subprocess avoids the misleading tiny numbers that come
from re-importing modules already cached in the current interpreter.
"""
from __future__ import annotations

import json
import statistics
import subprocess
import sys
from pathlib import Path

CORE_MODULES = (
    # brain.master_brain imports the brain package (and brain.tool_registry)
    # at module level, so measuring those separately double-counts the same
    # cold work. Only distinct entry points are measured.
    "brain.master_brain",
    "brain.web_dashboard",
    "benchmarks.core.runner",
    "reliability.soak_harness",
)
TARGET_S = 8.0
SLOW_MODULE_S = 2.0


def default_runner(module: str) -> float:
    """Return cold import seconds for one module, via a fresh interpreter."""
    code = (
        "import json,time,sys;"
        "t=time.perf_counter();"
        "import importlib;importlib.import_module(sys.argv[1]);"
        "print(json.dumps({'seconds':time.perf_counter()-t}))"
    )
    proc = subprocess.run(
        [sys.executable, "-B", "-c", code, module],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=120,
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or "import failed").strip()[:300])
    return float(json.loads(proc.stdout.strip().splitlines()[-1])["seconds"])


def measure(modules=None, runner=None) -> list[dict]:
    """Measure each module independently; a failure is recorded, not hidden."""
    runner = runner or default_runner
    out = []
    for name in (modules or CORE_MODULES):
        rec = {"module": name, "seconds": None, "error": None}
        try:
            rec["seconds"] = round(float(runner(name)), 6)
        except Exception as exc:  # noqa: BLE001
            rec["error"] = f"{type(exc).__name__}: {str(exc)[:200]}"
        out.append(rec)
    return out


def budget_report(measurements: list[dict], target_s: float = TARGET_S) -> dict:
    good = [m["seconds"] for m in measurements if m.get("seconds") is not None]
    failures = [m for m in measurements if m.get("error")]
    total = round(sum(good), 6)
    median = round(statistics.median(good), 6) if good else None
    slow = sorted((m for m in measurements if m.get("seconds") is not None),
                  key=lambda m: m["seconds"], reverse=True)
    return {
        "ok": not failures,
        "target_seconds": target_s,
        "total_seconds": total,
        "median_module_seconds": median,
        "slowest": slow[:3],
        "failed_modules": failures,
        "eligible": not failures and total < target_s,
        "note": ("Sum of independent cold imports of entry modules; transitive imports "
                 "are counted once. Upper bound, not wall-clock app boot."),
    }


def cache_plan(report: dict, threshold_s: float = SLOW_MODULE_S) -> dict:
    """Deterministic suggestions — no code is changed here."""
    actions = []
    for rec in report.get("slowest", []):
        if rec["seconds"] >= threshold_s:
            actions.append({
                "module": rec["module"],
                "action": "defer import behind lazy binding or pre-warm cache",
                "measured_seconds": rec["seconds"],
            })
    for rec in report.get("failed_modules", []):
        actions.append({"module": rec["module"], "action": "repair import before boot optimisation",
                        "error": rec["error"]})
    return {"ok": True, "actions": actions, "threshold_seconds": threshold_s}


def render_report(report: dict, plan: dict | None = None) -> str:
    from html import escape
    lines = ["<h2>Boot profile</h2>", "<table border='1'><tr><th>Module</th><th>Seconds</th><th>Note</th></tr>"]
    for rec in report.get("slowest", []) + report.get("failed_modules", []):
        lines.append("<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            escape(str(rec.get("module"))),
            escape(str(rec.get("seconds") if rec.get("seconds") is not None else "-")),
            escape(str(rec.get("error") or "")),
        ))
    lines.append("</table>")
    lines.append("<p>total={} target={} eligible={}</p>".format(
        escape(str(report.get("total_seconds"))),
        escape(str(report.get("target_seconds"))),
        escape(str(report.get("eligible"))),
    ))
    if plan:
        for action in plan.get("actions", []):
            lines.append("<p>{}: {}</p>".format(escape(str(action.get("module"))),
                                                 escape(str(action.get("action")))))
    return "\n".join(lines)
