"""Scheduling / resilience / config-CLI implementations (house code, stdlib only).

Behind #649-#700 of Hassan's second list: APScheduler, Celery, RQ, Dramatiq,
Huey, arq, Taskiq, BullMQ, Sidekiq, Oban, River, Asynq, Faktory, Cronicle,
Rundeck, supercronic, croniter, Quartz, Hangfire (scheduling); cachetools,
python-diskcache, aiocache, limits, slowapi, tenacity, backoff, pybreaker,
resilience4j, Polly, cockatiel, p-queue, bottleneck (resilience/rate limiting);
python-dotenv, Dynaconf, Hydra, OmegaConf, Typer, Click, Rich, Textual,
prompt_toolkit, Ink, Bubble Tea, Cobra, clap, Ratatui, Loguru, structlog, pino,
zap, tracing, pydantic-settings (config, CLI, TUI, logging).

Real cron parsing, real backoff/cache/limit arithmetic, real config precedence.
Nothing schedules, sleeps, sends or writes: every function returns a plan.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import math
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


# =========================================================================== #
# scheduling (APScheduler, Celery, RQ, Dramatiq, BullMQ, croniter, Quartz, …)
# =========================================================================== #
_CRON_FIELDS = (
    ("minute", 0, 59), ("hour", 0, 23), ("day", 1, 31),
    ("month", 1, 12), ("weekday", 0, 6),
)


def _cron_values(field: str, low: int, high: int) -> set:
    """Expand one cron field into the set of accepted integers."""
    values: set = set()
    for part in str(field).split(","):
        part = part.strip()
        if not part:
            continue
        step = 1
        if "/" in part:
            part, step_raw = part.split("/", 1)
            try:
                step = max(1, int(step_raw))
            except ValueError:
                step = 1
        if part in ("*", "?"):
            start, end = low, high
        elif "-" in part:
            a, b = part.split("-", 1)
            try:
                start, end = int(a), int(b)
            except ValueError:
                return set()
        else:
            try:
                start = end = int(part)
            except ValueError:
                return set()
        start = max(low, min(high, start))
        end = max(low, min(high, end))
        if end < start:
            start, end = end, start
        values.update(range(start, end + 1, step))
    return values


def cron_check(expr: str, count: int = 5, start: str = "") -> Dict[str, Any]:
    """Validate a 5-field cron expression and compute the next run times."""
    text = rb.clean(expr, 120)
    if not text:
        return {"ok": False, "error": "cron expression required",
                "example": {"expr": "*/15 9-17 * * 1-5"}}
    parts = text.split()
    if len(parts) != 5:
        return {"ok": True, "valid": False,
                "error": "expected 5 fields (min hour day month weekday), got %d" % len(parts),
                "verdict": "invalid cron"}
    sets = []
    for (name, low, high), field in zip(_CRON_FIELDS, parts):
        values = _cron_values(field, low, high)
        if not values:
            return {"ok": True, "valid": False, "error": "bad %s field: %r" % (name, field),
                    "verdict": "invalid cron"}
        sets.append(values)
    minutes, hours, days, months, weekdays = sets
    base = _dt.datetime.now().replace(second=0, microsecond=0)
    if start:
        try:
            base = _dt.datetime.fromisoformat(rb.clean(start, 40))
        except ValueError:
            pass
    runs: List[str] = []
    cursor = base
    limit = max(1, min(int(count or 5), 50))
    for _ in range(200000):
        cursor += _dt.timedelta(minutes=1)
        if (cursor.minute in minutes and cursor.hour in hours
                and cursor.day in days and cursor.month in months
                and (cursor.weekday() + 1) % 7 in weekdays):
            runs.append(cursor.isoformat(timespec="minutes"))
            if len(runs) >= limit:
                break
    if not runs:
        return {"ok": True, "valid": True, "expression": text, "next_runs": [],
                "verdict": "never fires in the scanned window"}
    gaps = []
    for i in range(1, len(runs)):
        a = _dt.datetime.fromisoformat(runs[i - 1])
        b = _dt.datetime.fromisoformat(runs[i])
        gaps.append(int((b - a).total_seconds() // 60))
    return {"ok": True, "valid": True, "expression": text, "next_runs": runs,
            "typical_gap_minutes": gaps[0] if gaps else None,
            "runs_per_day_estimate": round(1440 / gaps[0], 2) if gaps and gaps[0] else None,
            "verdict": "valid cron"}


def schedule_plan(jobs: Any, timezone: str = "UTC") -> Dict[str, Any]:
    """Plan recurring jobs: cadence, overlap policy, jitter and failure handling."""
    rows = []
    for item in _as_list(jobs):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("job"), 80),
                         "cron": rb.clean(item.get("cron") or "0 * * * *", 80),
                         "duration_s": _num(item.get("duration_s"), 60.0),
                         "critical": bool(item.get("critical"))})
        else:
            rows.append({"name": rb.clean(item, 80), "cron": "0 * * * *",
                         "duration_s": 60.0, "critical": False})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "jobs required",
                "example": {"jobs": [{"name": "backup", "cron": "0 3 * * *",
                                      "duration_s": 900, "critical": True}]}}
    plan = []
    problems = []
    for row in rows:
        check = cron_check(row["cron"], 2)
        if not check.get("valid"):
            problems.append("%s: %s" % (row["name"], check.get("error") or "invalid cron"))
            continue
        gap = check.get("typical_gap_minutes") or 0
        overlap = row["duration_s"] / 60.0 > gap if gap else False
        plan.append({"job": row["name"], "cron": row["cron"],
                     "every_minutes": gap,
                     "max_overlap_risk": bool(overlap),
                     "misfire_policy": "run immediately" if row["critical"] else "skip and log",
                     "jitter": "0-60s" if overlap else "none",
                     "alert_if": "no success within 2 intervals" if row["critical"]
                                 else "3 consecutive failures"})
    return {"ok": True, "jobs": len(plan), "timezone": rb.clean(timezone, 40) or "UTC",
            "plan": plan, "invalid": problems,
            "verdict": "plan ready" if not problems else "fix %d invalid cron(s)" % len(problems)}


def queue_plan(queues: Any, workers: int = 4) -> Dict[str, Any]:
    """Queue topology: priorities, retries, dead-letter and throughput math."""
    rows = []
    for item in _as_list(queues):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("queue"), 60),
                         "rate_per_s": _num(item.get("rate_per_s"), 10.0),
                         "task_s": _num(item.get("task_s"), 1.0),
                         "retries": int(item.get("retries") or 3)})
        else:
            rows.append({"name": rb.clean(item, 60), "rate_per_s": 10.0, "task_s": 1.0,
                         "retries": 3})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "queues required",
                "example": {"queues": [{"name": "default", "rate_per_s": 20, "task_s": 0.5}]}}
    pool = max(1, int(workers or 4))
    plan, needed = [], 0.0
    for row in rows:
        needed += row["rate_per_s"] * row["task_s"]
        plan.append({"queue": row["name"],
                     "workers_needed": round(row["rate_per_s"] * row["task_s"], 2),
                     "retry": {"attempts": row["retries"],
                               "backoff": "exponential 1s,2s,4s.. with jitter",
                               "dead_letter": "after the last attempt, park for inspection"},
                     "visibility_timeout_s": max(30, int(row["task_s"] * 10 + 30)),
                     "idempotency": "task key = sha256(payload) so retries never duplicate"})
    return {"ok": True, "queues": len(plan), "workers": pool,
            "workers_needed_total": round(needed, 2),
            "under_provisioned": needed > pool, "plan": plan,
            "verdict": ("add workers (need %.1f)" % needed) if needed > pool
                       else "capacity ok"}


def retry_policy(operation: Any) -> Dict[str, Any]:
    """Retry budget: attempts, exponential backoff with jitter, retry-on classes."""
    info = operation if isinstance(operation, dict) else {}
    attempts = max(1, min(int(info.get("attempts") or 4), 12))
    base_ms = max(50.0, _num(info.get("base_ms"), 200.0))
    factor = max(1.0, _num(info.get("factor"), 2.0))
    cap_ms = max(base_ms, _num(info.get("cap_ms"), 30000.0))
    delays, total = [], 0.0
    for attempt in range(attempts):
        raw = min(cap_ms, base_ms * (factor ** attempt))
        jitter = raw * 0.2
        delays.append({"attempt": attempt + 1, "min_ms": round(raw, 1),
                       "max_ms": round(raw + jitter, 1)})
        total += raw + jitter
    return {"ok": True, "attempts": attempts, "delays": delays,
            "worst_case_wait_s": round(total / 1000.0, 2),
            "retry_on": ["timeouts", "connection resets", "429", "5xx"],
            "never_retry": ["400", "401", "403", "404", "422", "non-idempotent writes "
                            "without an idempotency key"],
            "verdict": "%d attempts, up to %.1fs of waiting" % (attempts, total / 1000.0)}


# =========================================================================== #
# resilience (cachetools, diskcache, aiocache, limits, tenacity, pybreaker, …)
# =========================================================================== #
def cache_plan(namespaces: Any, budget_mb: float = 512.0) -> Dict[str, Any]:
    """Cache design: TTL per namespace, invalidation, sizes, stampede guard."""
    rows = []
    for item in _as_list(namespaces):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("ns"), 60),
                         "items_per_day": _num(item.get("items_per_day"), 1000.0),
                         "item_kb": _num(item.get("item_kb"), 1.0),
                         "volatile": bool(item.get("volatile", True))})
        else:
            rows.append({"name": rb.clean(item, 60), "items_per_day": 1000.0,
                         "item_kb": 1.0, "volatile": True})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "namespaces required",
                "example": {"namespaces": [{"name": "user-profile", "items_per_day": 5000,
                                            "item_kb": 2, "volatile": True}]}}
    budget = max(1.0, _num(budget_mb, 512.0))
    plan = []
    total_mb = 0.0
    for row in rows:
        ttl = 300 if row["volatile"] else 3600
        size_mb = row["items_per_day"] * row["item_kb"] / 1024.0
        total_mb += size_mb
        plan.append({"namespace": row["name"], "ttl_s": ttl,
                     "invalidate": "on write (delete key) + TTL as the safety net",
                     "estimated_mb_per_day": round(size_mb, 2),
                     "stampede_guard": "single-flight lock per key + jittered TTL",
                     "key": "prefix + sha256(identity)"})
    return {"ok": True, "namespaces": len(plan), "budget_mb": budget,
            "estimated_mb_per_day": round(total_mb, 2),
            "over_budget": total_mb > budget, "plan": plan,
            "verdict": "fits the budget" if total_mb <= budget else "raise budget or shorten TTLs"}


def rate_limit_plan(limit_per_min: float = 60.0, burst: float = 0.0,
                    keys: str = "per-ip") -> Dict[str, Any]:
    """Token-bucket / sliding-window sizing for a rate limit."""
    rate = max(0.1, _num(limit_per_min, 60.0))
    per_second = rate / 60.0
    burst_capacity = max(1.0, _num(burst, 0.0) or math.ceil(rate / 6.0))
    return {"ok": True, "limit_per_min": rate, "refill_per_s": round(per_second, 4),
            "burst": burst_capacity, "bucket_key": rb.clean(keys, 40) or "per-ip",
            "algorithm": "token bucket (smooth bursts) or sliding window (hard cap)",
            "reject": "429 + Retry-After: %d" % max(1, int(60 / rate)),
            "headroom": "alert at 80% of the budget before users notice",
            "verdict": "%.1f/min with burst %.0f" % (rate, burst_capacity)}


def breaker_plan(service: Any) -> Dict[str, Any]:
    """Circuit-breaker thresholds and the math behind them."""
    info = service if isinstance(service, dict) else {}
    window = max(5, int(info.get("window") or 20))
    failure_pct = rb.clamp(_num(info.get("failure_pct"), 50.0), 1.0, 100.0, 50.0)
    threshold = max(1, math.ceil(window * failure_pct / 100.0))
    cooldown = max(5, int(info.get("cooldown_s") or 30))
    probes = max(1, int(info.get("half_open_probes") or 3))
    return {"ok": True, "window": window, "open_after": threshold,
            "failure_pct": failure_pct, "cooldown_s": cooldown,
            "half_open_probes": probes,
            "states": ["closed (normal)", "open (fail fast)", "half-open (probe)"],
            "fail_fast": "return the cached/fallback answer instead of waiting",
            "verdict": "open after %d failures in %d calls" % (threshold, window)}


def bulkhead_plan(resources: Any) -> Dict[str, Any]:
    """Partition concurrency so one slow dependency cannot starve everything."""
    rows = []
    for item in _as_list(resources):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("pool"), 60),
                         "concurrency": max(1, int(item.get("concurrency") or 5)),
                         "queue": max(0, int(item.get("queue") or 10))})
        else:
            rows.append({"name": rb.clean(item, 60), "concurrency": 5, "queue": 10})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "resources required",
                "example": {"resources": [{"name": "db", "concurrency": 10, "queue": 20}]}}
    total = sum(r["concurrency"] for r in rows)
    return {"ok": True, "pools": len(rows), "total_concurrency": total,
            "plan": [{"pool": r["name"], "workers": r["concurrency"],
                      "max_queue": r["queue"],
                      "overflow": "reject fast (503) once the queue is full"}
                     for r in rows],
            "rule": "size each pool by the dependency's real capacity, not by request volume",
            "verdict": "%d pool(s), %d concurrent slot(s)" % (len(rows), total)}


# =========================================================================== #
# config + CLI + TUI + logging (dotenv, Dynaconf, Hydra, Typer, Click, Rich,
#                               Textual, prompt_toolkit, Ink, Cobra, clap, …)
# =========================================================================== #
def config_resolve(sources: Any) -> Dict[str, Any]:
    """Resolve layered configuration: later sources win, secrets get masked."""
    layers = []
    for item in _as_list(sources):
        if isinstance(item, dict) and isinstance(item.get("values"), dict):
            layers.append({"name": rb.clean(item.get("name") or "layer", 40),
                           "values": item["values"]})
    if not layers:
        return {"ok": False, "error": "sources required",
                "example": {"sources": [{"name": "defaults", "values": {"port": 8000}},
                                        {"name": "env", "values": {"port": 9000}}]}}
    resolved: Dict[str, Any] = {}
    provenance: Dict[str, str] = {}
    for layer in layers:
        for key, value in layer["values"].items():
            resolved[key] = value
            provenance[key] = layer["name"]
    masked = {}
    for key, value in resolved.items():
        low = str(key).lower()
        if any(w in low for w in ("secret", "token", "password", "key", "dsn", "url")):
            text = str(value)
            masked[key] = text[:4] + "*" * min(12, max(0, len(text) - 4))
        else:
            masked[key] = value
    return {"ok": True, "layers": [l["name"] for l in layers], "keys": len(resolved),
            "resolved": masked, "provenance": provenance,
            "precedence": "defaults < file < env < CLI flags",
            "verdict": "resolved from %d layer(s)" % len(layers)}


def cli_scaffold(commands: Any) -> Dict[str, Any]:
    """Plan a CLI surface: commands, global flags, exit codes, help layout."""
    rows = []
    for item in _as_list(commands):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("command"), 60),
                         "args": [rb.clean(a, 60) for a in _as_list(item.get("args"))],
                         "destructive": bool(item.get("destructive"))})
        else:
            rows.append({"name": rb.clean(item, 60), "args": [], "destructive": False})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "commands required",
                "example": {"commands": [{"name": "run", "args": ["--task"]}]}}
    return {"ok": True, "commands": len(rows),
            "plan": [{"command": r["name"], "args": r["args"],
                      "needs_confirm": r["destructive"]} for r in rows],
            "global_flags": ["--verbose", "--json", "--dry-run", "--config <path>"],
            "exit_codes": {"0": "success", "1": "user error", "2": "bad arguments",
                           "3": "external failure"},
            "help": "one sentence per command, one example per command",
            "rule": "destructive commands require --yes or an interactive confirmation",
            "verdict": "CLI plan ready"}


def log_plan(streams: Any, events_per_day: float = 1_000_000.0) -> Dict[str, Any]:
    """Logging plan: levels, format, sampling, redaction and volume."""
    rows = []
    for item in _as_list(streams):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("logger"), 60),
                         "level": rb.clean(item.get("level") or "INFO", 10).upper(),
                         "format": rb.clean(item.get("format") or "json", 10).lower()})
        else:
            rows.append({"name": rb.clean(item, 60), "level": "INFO", "format": "json"})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "streams required",
                "example": {"streams": [{"name": "app", "level": "INFO"}]}}
    events = max(0.0, _num(events_per_day, 1_000_000.0))
    bytes_per_event = 220
    daily_gb = events * bytes_per_event / (1024 ** 3)
    return {"ok": True, "streams": len(rows), "plan": rows,
            "daily_gb": round(daily_gb, 3),
            "rotation": "daily, keep 14 files, compress after 2",
            "sampling": "sample DEBUG at 1:100, always keep WARN+",
            "redaction": ["tokens", "cookies", "authorization headers", "emails",
                          "phone numbers", "API keys"],
            "correlation": "one request-id per request, propagated through every log line",
            "verdict": "plan ready (~%.2f GB/day)" % daily_gb}


def tui_plan(screens: Any) -> Dict[str, Any]:
    """Plan a terminal UI: panes, keybindings, resize and fallback behaviour."""
    rows = []
    for item in _as_list(screens):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("screen"), 60),
                         "panes": [rb.clean(p, 40) for p in _as_list(item.get("panes"))]})
        else:
            rows.append({"name": rb.clean(item, 60), "panes": []})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "screens required",
                "example": {"screens": [{"name": "dashboard", "panes": ["list", "detail"]}]}}
    return {"ok": True, "screens": len(rows),
            "plan": [{"screen": r["name"], "panes": r["panes"] or ["main"]} for r in rows],
            "keybindings": {"q": "quit", "/": "filter", "?": "help",
                            "tab": "next pane", "enter": "open"},
            "resize": "recompute layout on SIGWINCH; degrade to a single column under 80 cols",
            "fallback": "if not a TTY, print the plain-text view and exit 0",
            "verdict": "TUI plan ready"}


__all__ = ["cron_check", "schedule_plan", "queue_plan", "retry_policy",
           "cache_plan", "rate_limit_plan", "breaker_plan", "bulkhead_plan",
           "config_resolve", "cli_scaffold", "log_plan", "tui_plan"]