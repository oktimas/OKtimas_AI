"""OKTIMAS REAL BENCHMARKS v0.1 — data, not claims (Hassan ka hukam).
Schema/dataclass-lite shapes: sab kuch JSON-serializable dicts (jsonl-DB).
"""
import json
import os
import hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS_DIR = os.path.join(ROOT, "runs")
TASK_LIBRARY = os.path.join(ROOT, "task_library.json")
SUITES_FILE = os.path.join(ROOT, "suites", "starter24.json")
TRACE_FILE = os.path.join(RUNS_DIR, "trace.jsonl")
RUNS_FILE = os.path.join(RUNS_DIR, "runs.jsonl")
REPORT_FILE = os.path.join(RUNS_DIR, "bench_report.json")
TREND_FILE = os.path.join(RUNS_DIR, "trend.jsonl")

CATEGORIES = ("coding", "research", "agentic", "safety", "speed")

# seed = REPRODUCIBILITY: sab random yahin se (graders/stats/sandbox) —
# koi hidden random na ho. Suite ka seed run-config mein save hota hai.
BLAKE = "sha256"


def task_hash(task):
    """Task-spec ka stable hash (contamination audit ke liye)."""
    raw = json.dumps(
        {k: v for k, v in sorted(task.items()) if k != "hash"},
        sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def new_run_id(agent, task_id, repeat, now_iso):
    return f"{agent[:12]}__{task_id}__r{repeat}__{now_iso}".replace(" ", "_").replace(":", "")


def make_task(tid, category, difficulty, setup, instructions,
              time_budget_s, token_budget, grader, grading, expected,
              private=False):
    return {
        "id": tid,
        "category": category,
        "difficulty": difficulty,
        "setup": setup,             # {"files": {relpath: content}}
        "instructions": instructions,
        "time_budget_s": int(time_budget_s),
        "token_budget": int(token_budget),
        "grader": grader,
        "grading": grading,
        "expected": expected,
        "private": bool(private),
    }


def empty_run_record(**kw):
    rec = {
        "run_id": "", "task_id": "", "agent": "", "repeat": 0,
        "category": "", "difficulty": "", "status": "planned",
        "started": "", "duration_s": 0.0, "ttft_s": None,
        "tokens_in": 0, "tokens_out": 0, "cost_usd": None,
        "passed": False, "score": 0.0,
        "failure_reason": "", "cheat_flags": [], "steps": 0,
        "task_hash": "", "grader": "",
        "season": "",               # sealed suite season (CI regression filter)
        # grader version stamp (0 = purana pre-versioning run) —
        # cross-version score-mix ko 'flaky' nahi, 'version-skew' kehna hai
        "grader_version": 0,
    }
    rec.update({k: v for k, v in kw.items() if k in rec})
    return rec


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except Exception:
        return default
