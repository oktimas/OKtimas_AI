"""Profiling-domain implementations for Hassan's list #920 (2026-12-10).

Backs the performance-engineering repos of the batch:

    HPCToolkit, TAU, Scalasca, Vampir, likwid, py-spy, memray, scalene, austin

Every function is a deterministic *plan / audit / budget* computed from the data
the caller supplies.  Nothing samples a live process, reads /proc, spawns a
profiler or touches the network — the agent supplies measurements and gets a
decision back.  House code, stdlib only, offline.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if text.startswith("["):
            import json
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                return [p.strip() for p in text.split(",") if p.strip()]
        return [p.strip() for p in text.split(",") if p.strip()]
    if isinstance(value, dict):
        return list(value.items())
    return [value]


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


def _r4(value: float) -> float:
    return round(float(rb.clamp(value, -1e15, 1e15)), 4)


def profile_plan(samples: Any = None, threads: Any = 1, hz: Any = 100) -> Dict[str, Any]:
    """Size a sampling profile: samples needed for a given confidence and overhead."""
    n = len(_as_list(samples))
    rate = max(1, _int(hz, 100))
    workers = max(1, _int(threads, 1))
    seconds = n / float(rate) if n else 0.0
    overhead = _r4(100.0 * min(0.5, rate / 4000.0))
    enough = n >= 1000
    return {
        "ok": True,
        "samples": n,
        "sampling_hz": rate,
        "threads": workers,
        "wall_seconds": _r4(seconds),
        "estimated_overhead_pct": overhead,
        "thread_samples": n * workers,
        "verdict": ("enough samples for hotspot ranking" if enough
                    else f"collect more: {1000 - n} samples short of 1000"),
        "rule": "100 Hz is the safe default; >1 kHz buys resolution, not truth",
    }


def hotspot_report(samples: Any = None, top: Any = 10) -> Dict[str, Any]:
    """Rank self-time hotspots from (frame, count) samples or a frame->count map."""
    rows: List[tuple[str, float]] = []
    items = _as_list(samples)
    if isinstance(samples, dict):
        items = list(samples.items())
    for item in items:
        if isinstance(item, dict):
            name = rb.clean(item.get("frame") or item.get("name"), 120)
            count = _num(item.get("count") or item.get("samples"), 0.0)
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            name, count = rb.clean(item[0], 120), _num(item[1], 0.0)
        else:
            continue
        if name:
            rows.append((name, max(0.0, count)))
    if not rows:
        return _missing("samples", [("main.run", 420), ("io.read", 180)])
    rows.sort(key=lambda r: r[1], reverse=True)
    total = sum(c for _, c in rows) or 1.0
    keep = max(1, _int(top, 10))
    ranked = [{"frame": n, "samples": _r4(c), "share_pct": _r4(100.0 * c / total)}
              for n, c in rows[:keep]]
    head = ranked[0]
    return {
        "ok": True,
        "total_samples": _r4(total),
        "frames": len(rows),
        "top": ranked,
        "head_share_pct": head["share_pct"],
        "verdict": (f"{head['frame']} owns {head['share_pct']}% — optimise that first"
                    if head["share_pct"] >= 20 else
                    "no single hotspot above 20% — look for accumulation, not one call"),
        "rule": "fix the frame with the largest self-time, then re-measure",
    }


def roofline_check(flops: Any = 0, bytes_moved: Any = 0, peak_gflops: Any = 1000,
                   peak_gbs: Any = 900) -> Dict[str, Any]:
    """Arithmetic intensity vs the machine balance — are we compute- or memory-bound?"""
    f = max(0.0, _num(flops, 0.0))
    b = max(1e-9, _num(bytes_moved, 0.0))
    peak_f = max(1e-9, _num(peak_gflops, 1000.0))
    peak_b = max(1e-9, _num(peak_gbs, 900.0))
    intensity = f / b
    balance = peak_f / peak_b
    attainable = min(peak_f, intensity * peak_b)
    bound = "compute-bound" if intensity >= balance else "memory-bound"
    return {
        "ok": True,
        "arithmetic_intensity_flop_per_byte": _r4(intensity),
        "machine_balance": _r4(balance),
        "attainable_gflops": _r4(attainable),
        "attainable_pct_of_peak": _r4(100.0 * attainable / peak_f),
        "bound": bound,
        "verdict": (f"{bound}: {round(intensity, 2)} vs balance {round(balance, 2)} — "
                    + ("cut FLOPs or raise vector width" if bound == "compute-bound"
                       else "cut traffic: blocking, fusion, better layout")),
        "rule": "below the ridge point every extra FLOP is free and every byte costs",
    }


def trace_budget(events: Any = 1000, threads: Any = 8, event_bytes: Any = 64,
                 seconds: Any = 60) -> Dict[str, Any]:
    """How big a trace will get and whether it fits the buffer you have."""
    n = max(0, _int(events, 1000))
    t = max(1, _int(threads, 8))
    size = float(event_bytes if _num(event_bytes, 64) > 0 else 64)
    dur = max(0.0, _num(seconds, 60.0))
    total_events = n * t * max(1.0, dur)
    raw_bytes = total_events * size
    compressed = raw_bytes * 0.35
    per_second = n * t
    return {
        "ok": True,
        "events_per_second": _r4(per_second),
        "total_events": _r4(total_events),
        "raw_mb": _r4(raw_bytes / 1e6),
        "compressed_mb": _r4(compressed / 1e6),
        "fits_1gb_buffer": compressed <= 1e9,
        "verdict": ("trace fits a 1 GB buffer; keep full detail" if compressed <= 1e9
                    else "over 1 GB compressed — enable filtering or shorter windows"),
        "rule": "trace size = events/s x threads x seconds x record size, then ~0.35 compression",
    }


__all__ = ["profile_plan", "hotspot_report", "roofline_check", "trace_budget"]
