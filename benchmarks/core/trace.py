"""Trace Recorder — har run har step jsonl mein (queryable + replay)."""
import os
import json
import time

from . import schema


def _append(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def record_run(rec):
    _append(schema.RUNS_FILE, rec)


def record_event(run_id, step, kind, data):
    _append(schema.TRACE_FILE, {
        "run_id": run_id, "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "step": step, "kind": kind,           # prompt|reply|file|cmd|grade|cheat|budget
        "data": data if isinstance(data, (dict, list)) else {"text": str(data)[:400]}})


def tail_events(run_id, limit=400):
    got = []
    try:
        with open(schema.TRACE_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    e = json.loads(line)
                except Exception:
                    continue
                if e.get("run_id") == run_id:
                    got.append(e)
                    if len(got) >= limit:
                        return got
    except FileNotFoundError:
        pass
    return got


def load_runs():
    runs = []
    try:
        with open(schema.RUNS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        runs.append(json.loads(line))
                    except Exception:
                        pass
    except FileNotFoundError:
        pass
    return runs


def replay(run_id):
    evs = tail_events(run_id, 2000)
    if not evs:
        return f"ℹ️ run {run_id} ke events naye record par nahi mile"
    lines = [f"▶️ REPLAY {run_id} — {len(evs)} events"]
    for e in evs[:120]:
        d = e.get("data", {})
        if isinstance(d, dict):
            txt = d.get("text", "") or "; ".join(
                f"{k}={str(v)[:60]}" for k, v in list(d.items())[:6])
        else:
            txt = str(d)
        lines.append(f"  {e.get('step')} [{e.get('kind')}] {txt[:160]}")
    return "\n".join(lines)
