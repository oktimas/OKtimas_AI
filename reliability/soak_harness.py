#!/usr/bin/env python
"""Mission #45 — 7-day soak harness with honest mode separation.

A simulated soak can be run quickly for harness self-tests. A live soak is
only labelled complete when real wall-clock time actually elapsed and the
probe stayed clean. This module does NOT start a 7-day run by itself.

Usage:
    python -B -m reliability.soak_harness demo --hours 0.001
    python -B -m reliability.soak_harness config --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

MODES = ("simulated", "live")


@dataclass
class SoakConfig:
    duration_hours: float = 168.0
    interval_s: float = 60.0
    max_failures: int = 0
    mode: str = "simulated"
    label: str = "phase5-soak"

    def validate(self) -> None:
        if self.mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if float(self.duration_hours) <= 0:
            raise ValueError("duration_hours must be > 0")
        if float(self.interval_s) <= 0:
            raise ValueError("interval_s must be > 0")
        if int(self.max_failures) < -1:
            raise ValueError("max_failures must be >= 0 (-1 disables cap)")


@dataclass
class SoakCycle:
    index: int
    ts: str
    ok: bool
    latency_s: float
    note: str = ""


def run_soak(probe: Callable[[int], Any],
             config: SoakConfig,
             stop_event: Any = None,
             sleeper: Callable[[float], None] = time.sleep,
             clock: Callable[[], float] = time.monotonic) -> Dict[str, Any]:
    """Run repeated probes until deadline, failure cap, or stop signal.

    ``sleeper`` and ``clock`` are injectable so tests are fast and
    deterministic. A live claim still requires real values in production.
    """
    config.validate()
    started = clock()
    deadline = started + float(config.duration_hours) * 3600.0
    cycles: List[SoakCycle] = []
    failures = 0
    stopped = False
    index = 0

    while True:
        if stop_event is not None and hasattr(stop_event, "is_set") \
                and stop_event.is_set():
            stopped = True
            break
        t0 = clock()
        note = ""
        try:
            ok = bool(probe(index))
        except Exception as exc:                            # noqa: BLE001
            ok = False
            note = f"{type(exc).__name__}: {str(exc)[:200]}"
        latency = clock() - t0
        cycles.append(SoakCycle(index, datetime.now().isoformat(timespec="seconds"),
                                ok, round(latency, 6), note))
        if not ok:
            failures += 1
        if config.max_failures >= 0 and failures > config.max_failures:
            break
        now = clock()
        if now >= deadline:
            break
        remaining = deadline - now
        if remaining > 0:
            sleeper(min(float(config.interval_s), remaining))
        index += 1

    ended = clock()
    elapsed = ended - started
    completed = (not stopped and ended >= deadline
                 and (config.max_failures < 0
                      or failures <= config.max_failures))
    report = {
        "label": config.label,
        "mode": config.mode,
        "started": datetime.now().isoformat(timespec="seconds"),
        "planned_hours": float(config.duration_hours),
        "planned_seconds": float(config.duration_hours) * 3600.0,
        "actual_seconds": round(elapsed, 6),
        "interval_s": float(config.interval_s),
        "max_failures": int(config.max_failures),
        "cycles": len(cycles),
        "failures": failures,
        "stopped_early": stopped,
        "completed": completed,
        "detail": [asdict(c) for c in cycles],
    }
    report["verdict"] = evaluate_report(report)
    return report


def evaluate_report(report: Dict[str, Any]) -> Dict[str, Any]:
    """Honest verdict: simulated evidence never certifies M5."""
    mode = str(report.get("mode", "simulated"))
    completed = bool(report.get("completed"))
    failures = int(report.get("failures", 0) or 0)
    max_failures = int(report.get("max_failures", 0) or 0)
    clean = max_failures < 0 or failures <= max_failures

    if mode == "simulated":
        status = "simulated-complete" if completed and clean \
            else "simulated-incomplete"
        return {
            "status": status,
            "eligible_for_m5": False,
            "reason": "Simulated soak proves the harness only, not production.",
        }
    if completed and clean:
        return {
            "status": "live-clean",
            "eligible_for_m5": bool(report.get("actual_seconds", 0)
                                    >= report.get("planned_seconds", 1)),
            "reason": ("Live duration and probes met the configured"
                       " thresholds; attach evidence log before certifying."),
        }
    return {
        "status": "live-incomplete",
        "eligible_for_m5": False,
        "reason": "Live soak stopped early or exceeded the failure cap.",
    }


def write_report(report: Dict[str, Any], path: str) -> str:
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return target


def _demo_probe(index: int) -> bool:
    return index % 97 != 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="soak-harness")
    sub = ap.add_subparsers(dest="cmd")

    demo = sub.add_parser("demo", help="fast simulated soak self-test")
    demo.add_argument("--hours", type=float, default=0.001)
    demo.add_argument("--interval", type=float, default=0.0002)
    demo.add_argument("--report", default="")

    config = sub.add_parser("config", help="show 7-day config / dry-run plan")
    config.add_argument("--mode", choices=MODES, default="simulated")
    config.add_argument("--hours", type=float, default=168.0)
    config.add_argument("--interval", type=float, default=60.0)
    config.add_argument("--dry-run", action="store_true")
    config.add_argument("--confirm-real-time", action="store_true",
                        help="required for any live run")
    config.add_argument("--report", default="")

    args = ap.parse_args(argv)
    if args.cmd == "demo":
        cfg = SoakConfig(duration_hours=args.hours,
                         interval_s=args.interval,
                         mode="simulated", label="phase5-soak-demo")
        report = run_soak(_demo_probe, cfg)
        print(json.dumps({
            "mode": report["mode"],
            "cycles": report["cycles"],
            "failures": report["failures"],
            "completed": report["completed"],
            "verdict": report["verdict"],
        }, ensure_ascii=False, indent=2))
        if args.report:
            print("REPORT:", write_report(report, args.report))
        return 0
    if args.cmd == "config":
        cfg = SoakConfig(duration_hours=args.hours,
                         interval_s=args.interval, mode=args.mode)
        cfg.validate()
        payload = {"config": asdict(cfg), "dry_run": bool(args.dry_run)}
        if args.mode == "live" and not args.confirm_real_time:
            payload["blocked"] = (
                "Live soak needs --confirm-real-time and Hassan approval.")
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 2
        if args.dry_run:
            payload["verdict"] = evaluate_report({
                "mode": cfg.mode, "completed": False, "failures": 0,
                "max_failures": cfg.max_failures,
                "actual_seconds": 0, "planned_seconds": cfg.duration_hours * 3600,
            })
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        print("Harness config only. Use run_soak(probe, cfg) from approved code.")
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
