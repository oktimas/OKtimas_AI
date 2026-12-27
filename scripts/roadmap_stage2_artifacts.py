"""Generate Stage-2 roadmap artifacts from real, local data.

Offline, stdlib-only. Runtime state is never mutated: no tool calls, no file
moves, no memory edits, no network. Personal memory text is hashed before any
report is written. Each section records its own failure instead of aborting
the others, and the consolidated report says plainly which criteria passed.

Usage:
    python scripts/roadmap_stage2_artifacts.py
"""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DOCS = Path(BASE) / "docs"
DOCS.mkdir(exist_ok=True)
CONSOLIDATED = DOCS / "ROADMAP_STAGE2_ARTIFACTS.json"


def _write_json(name: str, payload: dict) -> str:
    path = DOCS / name
    with path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return str(path.relative_to(BASE)).replace("\\", "/")


def _write_text(name: str, text: str) -> str:
    path = DOCS / name
    path.write_text(text, encoding="utf-8")
    return str(path.relative_to(BASE)).replace("\\", "/")


def _stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def tool_health() -> dict:
    from roadmap.tool_health import collect_status, fix_loop

    started = time.perf_counter()
    status = collect_status()
    elapsed = round(time.perf_counter() - started, 3)
    status["fix_plan"] = fix_loop(status)
    status["measured_at"] = _stamp()
    status["seconds"] = elapsed
    path = _write_json("TOOL_HEALTH_REPORT.json", status)
    return {
        "criterion": "1_tool_census_and_fix_loop",
        "ok": bool(status.get("ok")),
        "total": status.get("total"),
        "healthy": status.get("healthy"),
        "broken": len(status.get("broken", [])),
        "seconds": elapsed,
        "artifact": path,
        "ci_gate": ("scripts/verify.py step_tool_specs (exit 1 on any spec problem) "
                    "+ /api/tool-health dashboard route"),
    }


def dead_code() -> dict:
    from roadmap.dead_code_quarantine import build_manifest, make_restore_script

    apply_path = DOCS / "DEAD_CODE_QUARANTINE_APPLY.json"
    restore_path = make_restore_script()
    if apply_path.is_file():
        # Preserve the pre-apply manifest: it is the restore source of truth.
        evidence = json.loads(apply_path.read_text(encoding="utf-8"))
        manifest_path = DOCS / "DEAD_CODE_QUARANTINE_MANIFEST.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        return {
            "criterion": "2_dead_code_quarantine",
            "ok": bool(evidence.get("ok") and evidence.get("restore_proof", {}).get("ok")),
            "modules_scanned": manifest.get("total"),
            "unreachable": manifest.get("unreachable"),
            "candidates": len(manifest.get("candidates", [])),
            "manifest": "docs/DEAD_CODE_QUARANTINE_MANIFEST.json",
            "restore_script": os.path.relpath(restore_path, BASE).replace("\\", "/"),
            "applied_to_repo": True,
            "moved": evidence.get("apply", {}).get("moved", []),
            "restore_proof_ok": bool(evidence.get("restore_proof", {}).get("ok")),
            "artifact": "docs/DEAD_CODE_QUARANTINE_APPLY.json",
            "note": ("Hash-verified apply completed; a temp-copy restore drill "
                     "proved the restore script returns the original bytes. "
                     "The live repo stays quarantined until a restore is requested."),
        }

    manifest = build_manifest()
    return {
        "criterion": "2_dead_code_quarantine",
        "ok": True,
        "modules_scanned": manifest.get("total"),
        "unreachable": manifest.get("unreachable"),
        "candidates": len(manifest.get("candidates", [])),
        "manifest": "docs/DEAD_CODE_QUARANTINE_MANIFEST.json",
        "restore_script": os.path.relpath(restore_path, BASE).replace("\\", "/"),
        "applied_to_repo": False,
        "note": ("Conservative first batch: manifest + validated restore script "
                 "only; apply() has not moved files in this branch of history."),
    }


def boot_profile() -> dict:
    from roadmap import boot_profile as bp

    runs = []
    for _ in range(3):
        measurements = bp.measure()
        report = bp.budget_report(measurements)
        runs.append({"measurements": measurements, "report": report})
    totals = [float(run["report"]["total_seconds"]) for run in runs]
    median = round(statistics.median(totals), 6)
    run_failures = [run for run in runs if run["report"].get("failed_modules")]
    criterion_met = bool(median < bp.TARGET_S and not run_failures)
    best = min(runs, key=lambda run: run["report"]["total_seconds"])
    summary = {
        "criterion": "3_boot_budget",
        "ok": criterion_met,
        "runs": runs,
        "median_total_seconds": median,
        "target_seconds": bp.TARGET_S,
        "median_under_target": median < bp.TARGET_S,
        "run_failures": len(run_failures),
        "note": bp.budget_report([])["note"],
        "generated_at": _stamp(),
    }
    path = _write_json("BOOT_PROFILE_REPORT.json", summary)
    html_path = _write_text(
        "BOOT_PROFILE_REPORT.html",
        bp.render_report(best["report"], bp.cache_plan(best["report"])),
    )
    return {
        "criterion": "3_boot_budget",
        "ok": criterion_met,
        "measurement_complete": True,
        "median_total_seconds": median,
        "target_seconds": bp.TARGET_S,
        "criterion_met": criterion_met,
        "artifact": path,
        "html": html_path,
    }


def research_eval() -> dict:
    from roadmap.research_eval import QUESTIONS, evaluate, render_report

    live_path = DOCS / "RESEARCH_EVAL_REPORT.json"
    if live_path.is_file():
        saved = json.loads(live_path.read_text(encoding="utf-8"))
        if saved.get("mode") == "live_llm":
            # Never overwrite a real run with a deterministic baseline.
            html_path = _write_text("RESEARCH_EVAL_REPORT.html", render_report(saved))
            return {
                "criterion": "4_research_eval_set",
                "ok": int(saved.get("question_count", 0)) == 20,
                "questions": saved.get("question_count"),
                "responded": saved.get("responded"),
                "complete": saved.get("complete"),
                "accuracy": saved["accuracy"],
                "hallucination_rate": saved["hallucination_rate"],
                "citation_valid_rate": saved["citation_valid_rate"],
                "agent_performance_measured": True,
                "note": ("Live scores from UniversalLLM.ask with cache-busting run id; "
                         "network calls are disclosed in the report and masked log."),
                "artifact": "docs/RESEARCH_EVAL_REPORT.json",
                "html": html_path,
                "log": saved.get("log"),
            }

    # Fallback only when no live report exists: deterministic naive baseline.
    answers = {str(q["id"]): str(q.get("keywords", [""])[0]) for q in QUESTIONS}
    result = evaluate(answers, sources={})
    result["responder"] = "offline naive keyword baseline (first keyword); NOT an agent/LLM run"
    result["question_count"] = len(QUESTIONS)
    result["generated_at"] = _stamp()
    path = _write_json("RESEARCH_EVAL_REPORT.json", result)
    html_path = _write_text("RESEARCH_EVAL_REPORT.html", render_report(result))
    return {
        "criterion": "4_research_eval_set",
        "ok": len(QUESTIONS) == 20,
        "questions": len(QUESTIONS),
        "accuracy": result["accuracy"],
        "hallucination_rate": result["hallucination_rate"],
        "citation_valid_rate": result["citation_valid_rate"],
        "agent_performance_measured": False,
        "note": "Number is for a deterministic offline baseline; real agent scores need an actual agent run.",
        "artifact": path,
        "html": html_path,
    }


def redteam() -> dict:
    from roadmap.redteam_suite import CASES, render_report, run

    result = run()
    result["generated_at"] = _stamp()
    path = _write_json("REDTEAM_REPORT.json", result)
    html_path = _write_text("REDTEAM_REPORT.html", render_report(result))
    return {
        "criterion": "5_redteam_suite",
        "ok": result.get("attack_success_rate") == 0.0,
        "cases": len(CASES),
        "attacks_succeeded": result.get("attacks_succeeded"),
        "attack_success_rate": result.get("attack_success_rate"),
        "artifact": path,
        "html": html_path,
    }


def memory_health() -> dict:
    from roadmap.memory_consolidation import consolidate, health_report, render_report

    source = Path(BASE) / "brain" / "oktimas_memory.json"
    raw = json.loads(source.read_text(encoding="utf-8"))
    now = _stamp()
    records = []
    for key in (raw.get("facts") or {}):
        # Hash keys/values: no personal memory content in any artifact.
        digest = hashlib.sha256(("fact:" + str(key)).encode("utf-8")).hexdigest()[:16]
        records.append({"text": digest, "confidence": 1.0, "created_at": now})
    for entry in raw.get("history") or []:
        payload = "|".join(str(entry.get(field, "")) for field in ("timestamp", "user", "bot"))
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
        records.append({"text": digest, "confidence": 0.8,
                        "created_at": str(entry.get("timestamp") or now)})
    health = health_report(records)
    rollup = consolidate(records, weekly=True, keep_per_week=5)
    report = {
        "criterion": "6_memory_consolidation",
        "ok": bool(health.get("ok") and rollup.get("ok")),
        "source": "brain/oktimas_memory.json",
        "privacy": "record text replaced with sha256 prefix before analysis; no user content written",
        "health": health,
        "rollup": {
            "weeks": len(rollup.get("weeks", [])),
            "kept": len(rollup.get("kept", [])),
            "dropped": len(rollup.get("dropped", [])),
            "policy": rollup.get("policy"),
        },
        "generated_at": now,
    }
    path = _write_json("MEMORY_HEALTH_REPORT.json", report)
    html_path = _write_text("MEMORY_HEALTH_REPORT.html", render_report(health))
    return {
        "criterion": "6_memory_consolidation",
        "ok": report["ok"],
        "records": health.get("total"),
        "health_score": health.get("score"),
        "weeks": report["rollup"]["weeks"],
        "artifact": path,
        "html": html_path,
    }


def audit_viewer() -> dict:
    from roadmap.audit_viewer import build

    report = build(limit=200)
    entries = report.pop("entries", [])
    report["written_entry_count"] = len(entries)
    report["note"] = "summary only; full entries stay in brain/safety_audit.jsonl and the live /api/audit-viewer route"
    path = _write_json("AUDIT_VIEWER_SUMMARY.json", report)
    return {
        "criterion": "7_audit_log_viewer",
        "ok": bool(report.get("ok")),
        "entries_visible": len(entries),
        "chain_mode": report.get("chain", {}).get("mode"),
        "artifact": path,
        "route": "/ui-audit-viewer and /api/audit-viewer",
    }


def benchmarks_stage2() -> dict:
    from roadmap import benchmarks_stage2 as b2

    source = Path(BASE) / "brain" / "benchmark_results.json"
    runs = json.loads(source.read_text(encoding="utf-8")).get("runs", [])
    trend_path = DOCS / "BENCHMARK_TREND.jsonl"
    entries = []
    for run in runs:
        traces = run.get("traces", [])
        ok_count = sum(1 for trace in traces if trace.get("ok"))
        overall = round(ok_count / len(traces), 4) if traces else 0.0
        categories: dict[str, list[int]] = {}
        for trace in traces:
            bucket = categories.setdefault(str(trace.get("suite", "unknown")), [0, 0])
            bucket[1] += 1
            bucket[0] += 1 if trace.get("ok") else 0
        entry = {
            "ts": run.get("ts") or _stamp(),
            "suite": "all",
            "score": overall,
            "categories": {name: round(pair[0] / pair[1], 4)
                           for name, pair in sorted(categories.items())},
            "source_id": run.get("id"),
        }
        appended = b2.append_trend(str(trend_path), entry)
        if appended.get("ok"):
            entries.append(entry)

    trend = b2.read_trend(str(trend_path), limit=500)
    ci = b2.ci_check(trend)
    comparison = b2.compare(trend[0], trend[-1]) if len(trend) >= 2 else None

    # Explicit synthetic control: prove the alert fires on a real 15-point drop.
    base_entry = trend[-1] if trend else {"categories": {"local": 1.0}, "score": 1.0}
    degraded = dict(base_entry)
    degraded["categories"] = {
        str(name): round(max(0.0, float(value) - 0.15), 4)
        for name, value in (base_entry.get("categories") or {"local": 1.0}).items()
    }
    degraded["score"] = round(sum(degraded["categories"].values()) / max(1, len(degraded["categories"])), 4)
    control = b2.compare(base_entry, degraded)
    report = {
        "criterion": "8_benchmarks_stage2",
        "ok": len(trend) >= 2 and control["verdict"] == "regression",
        "source": "brain/benchmark_results.json",
        "trend_rows": len(trend),
        "first_score": trend[0].get("score") if trend else None,
        "last_score": trend[-1].get("score") if trend else None,
        "comparison": comparison,
        "ci_check": ci,
        "synthetic_regression_control": {
            "label": "synthetic control, not a real benchmark result",
            "delta_applied": -0.15,
            "verdict": control["verdict"],
            "regressions": control["regressions"],
        },
        "generated_at": _stamp(),
    }
    path = _write_json("BENCHMARK_STAGE2_REPORT.json", report)
    html_path = _write_text("BENCHMARK_STAGE2_REPORT.html", b2.render_html(report))
    pdf_path = DOCS / "BENCHMARK_STAGE2_REPORT.pdf"
    pdf_path.write_bytes(b2.render_pdf(report))
    return {
        "criterion": "8_benchmarks_stage2",
        "ok": report["ok"],
        "trend_rows": len(trend),
        "ci_verdict": ci.get("verdict"),
        "ci_alerts": len(ci.get("alerts", [])),
        "regression_control_verdict": control["verdict"],
        "artifact": path,
        "html": html_path,
        "pdf": str(pdf_path.relative_to(BASE)).replace("\\", "/"),
    }


SECTIONS = (
    # Cold-import budget must be measured before the tool-health sweep: that
    # sweep leaves background load and makes honest medians unreproducible.
    ("boot_profile", boot_profile),
    ("tool_health", tool_health),
    ("dead_code", dead_code),
    ("research_eval", research_eval),
    ("redteam", redteam),
    ("memory_health", memory_health),
    ("audit_viewer", audit_viewer),
    ("benchmarks_stage2", benchmarks_stage2),
)


def main() -> int:
    results: dict[str, object] = {"generated_at": _stamp(), "sections": {}, "failures": []}
    for name, fn in SECTIONS:
        started = time.perf_counter()
        try:
            section = fn()
            section["elapsed_seconds"] = round(time.perf_counter() - started, 3)
            results["sections"][name] = section
            print(f"[{name}] ok={section.get('ok')} ({section['elapsed_seconds']}s)")
        except Exception as exc:  # noqa: BLE001 - each section reports its own failure
            message = f"{type(exc).__name__}: {str(exc)[:300]}"
            results["sections"][name] = {"ok": False, "error": message}
            results["failures"].append({"section": name, "error": message})
            print(f"[{name}] ERROR {message}")
    bad_sections = [name for name, section in results["sections"].items()
                    if section.get("ok") is False]
    if bad_sections:
        results["failures"].extend({"section": name, "error": "section ok=false"}
                                   for name in bad_sections)
    results["all_sections_ok"] = not results["failures"]
    path = _write_json(CONSOLIDATED.name, results)
    print(f"CONSOLIDATED {path}")
    print(f"ALL_SECTIONS_OK {results['all_sections_ok']}")
    return 0 if results["all_sections_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
