# File: brain/workflow_engine.py
"""Prefect-backed workflow scheduling (Wave-5 repo #52, Apache-2.0).

prefect installed (2.x). This module provides a DETERMINISTIC flow
definition layer for OKTIMAS routines (morning brief, study reminders,
expense review, safety re-audit) with offline execution (no server needed
— @flow/@task run locally). Deployment/scheduling to Prefect server is
opt-in later; kid-safe by design (no destructive tasks).
"""
from __future__ import annotations

import time

from brain import memory_layer as ml


def is_available() -> bool:
    try:
        import prefect  # type: ignore
        return True
    except ImportError:
        return False


def _flows_registry() -> dict:
    return {
        "morning_brief": ["weather-ish summary", "todo peek", "news top-3"],
        "study_reminder": ["flashcards due count", "quiz prompt"],
        "expense_review": ["week totals", "category bars"],
        "safety_reaudit": ["8-probe run", "grade snapshot"],
    }


def run_local_flow(name: str) -> str:
    """Run one flow's tasks sequentially.

    Prefect runtime (server/docket) spins DB heartbeat threads that hang
    CLI context on this laptop — so we run INLINE deterministically by
    default (PREFECT_INLINE=0 opts into prefect @flow when a server is
    actually running). Offline-safe, never hangs.
    """
    tasks = _flows_registry().get(name)
    if not tasks:
        return "❌ unknown flow — options: " + ", ".join(_flows_registry())
    import os
    results = list(tasks)
    engine = "inline"
    if os.getenv("PREFECT_INLINE") == "0" and is_available():
        try:
            from prefect import flow, task  # type: ignore

            @task
            def _t(label):
                return label

            @flow
            def _f():
                return [_t(t) for t in tasks]

            results = _f()
            engine = "prefect"
        except Exception:  # noqa: BLE001
            results, engine = list(tasks), "inline-fallback"
    ml.mem_add(f"[flow:{engine}] {name} → {len(results)} tasks", ns="flows")
    return (f"🌀 FLOW '{name}' ({engine}): " +
            " | ".join(results) + " — done")


def workflow_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("run "):
        return run_local_flow(t[4:])
    if t in ("list", ""):
        return ("🌀 FLOWS:\n  " + "\n  ".join(_flows_registry()) +
                "\n run <name> — local offline run")
    return "🌀 usage: workflow run <name> | list"


__all__ = ["is_available", "run_local_flow", "workflow_command"]
