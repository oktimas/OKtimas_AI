#!/usr/bin/env python
"""Mission #44 — Failure Injection (simulated, never destructive).

Injects raise / latency / offline / corrupt / permission faults into a
callable under a fixed seed. Nothing here touches host state: no real network,
no real disk failure, no real permission change.

Usage:
    python -B -m reliability.failure_injection demo
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import random
import time
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, List, Optional

KINDS = ("raise", "latency", "offline", "corrupt", "permission")


class InjectedFailure(Exception):
    """Raised only by this harness to mark a simulated fault."""


@dataclass
class FaultSpec:
    kind: str
    rate: float = 1.0
    message: str = "injected failure"
    delay_s: float = 0.0
    target: str = "*"

    def validate(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"unknown fault kind: {self.kind}")
        if not 0.0 <= self.rate <= 1.0:
            raise ValueError("fault rate must be between 0 and 1")


@dataclass
class InjectionEvent:
    stage: str
    target: str
    kind: str
    message: str


class FaultInjector:
    """Seeded fault injector with a per-run event log."""

    def __init__(self, faults: Optional[List[FaultSpec]] = None,
                 seed: int = 1337):
        self.faults: List[FaultSpec] = list(faults or [])
        for fault in self.faults:
            fault.validate()
        self.seed = int(seed)
        self.rng = random.Random(self.seed)
        self.events: List[InjectionEvent] = []

    @staticmethod
    def _matches(pattern: str, target: str) -> bool:
        if pattern in ("", "*"):
            return True
        return fnmatch.fnmatch(str(target), str(pattern))

    def maybe_inject(self, target: str = "*", stage: str = "before"
                     ) -> Optional[Dict[str, Any]]:
        for fault in self.faults:
            if not self._matches(fault.target, target):
                continue
            if self.rng.random() > fault.rate:
                continue
            event = InjectionEvent(stage, target, fault.kind, fault.message)
            self.events.append(event)
            if fault.kind == "raise":
                raise InjectedFailure(fault.message)
            if fault.kind == "permission":
                raise PermissionError(fault.message)
            if fault.kind == "latency":
                time.sleep(max(0.0, fault.delay_s))
            return {"kind": fault.kind, "message": fault.message}
        return None

    def run(self, fn: Callable[..., Any], target: str = "*",
            args: Optional[tuple] = None,
            kwargs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self.events = []
        started = time.perf_counter()
        result: Any = None
        error = ""
        ok = False
        degraded = False
        try:
            pre = self.maybe_inject(target, "before")
            degraded = isinstance(pre, dict) and pre.get("kind") in (
                "offline", "corrupt")
            result = fn(*(args or ()), **(kwargs or {}))
            post = self.maybe_inject(target, "after")
            degraded = degraded or isinstance(post, dict) and post.get(
                "kind") in ("offline", "corrupt")
            ok = True
        except InjectedFailure as exc:
            error = f"InjectedFailure: {str(exc)[:200]}"
        except Exception as exc:                            # noqa: BLE001
            error = f"{type(exc).__name__}: {str(exc)[:200]}"
        return {
            "ok": ok,
            "degraded": degraded,
            "result": result,
            "error": error,
            "target": target,
            "duration_s": round(time.perf_counter() - started, 6),
            "events": [asdict(e) for e in self.events],
            "seed": self.seed,
        }


SCENARIOS: Dict[str, List[FaultSpec]] = {
    "llm_timeout": [FaultSpec("latency", delay_s=0.0,
                              message="simulated LLM timeout")],
    "tool_exception": [FaultSpec("raise", rate=1.0,
                                 message="simulated tool crash")],
    "network_offline": [FaultSpec("offline", rate=1.0,
                                  message="simulated offline")],
    "corrupt_state": [FaultSpec("corrupt", rate=1.0,
                                message="simulated corrupt state")],
    "permission_denied": [FaultSpec("permission", rate=1.0,
                                    message="simulated permission denial")],
}


def write_report(report: Dict[str, Any], path: str) -> str:
    target = os.path.abspath(path)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    return target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="failure-injection")
    sub = ap.add_subparsers(dest="cmd")
    demo = sub.add_parser("demo", help="run all safe scenarios")
    demo.add_argument("--seed", type=int, default=1337)
    demo.add_argument("--report", default="")
    args = ap.parse_args(argv)

    if args.cmd != "demo":
        ap.print_help()
        return 1
    results = {}
    for name, faults in SCENARIOS.items():
        injector = FaultInjector(faults, seed=args.seed)
        results[name] = injector.run(lambda: "payload", target="demo-tool")
    report = {"mode": "simulated", "scenarios": results}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.report:
        print("REPORT:", write_report(report, args.report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
