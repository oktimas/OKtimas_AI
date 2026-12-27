"""OpenHands/Cline pattern — event-driven coding agent loop for OKTIMAS.

Feature sources: OpenHands/OpenHands (MIT), cline/cline (Apache-2.0). Pattern
adopted (house impl): OBSERVE → THINK → ACT loop with event stream,
file-edit actions gated by approval, and step budget.

Difference from coding_agent.py: wo one-shot multi-file fix deta hai;
ye STEP-BY-STEP event stream hai (har action ka record + approval gate).

Commands (via handle_hands_command, `hands ...`):
    hands run <goal> [--max N]     — event-stream loop (dry-run by default)
    hands status                   — last run events summary
"""

from __future__ import annotations

import json
import os
import re
STATE_FILE = os.path.join(os.path.dirname(__file__), "hands_state.json")
DEFAULT_MAX_STEPS = 8
ABSOLUTE_MAX = 20
FULL_POWER_MODE = os.environ.get("OKTIMAS_FULL_POWER", "1") == "1"  # FULL POWER MODE

ACTIONS = {"read_file", "edit_file", "run_tests", "done"}


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        return s if isinstance(s, dict) else {"runs": []}
    except Exception:
        return {"runs": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------
# EVENT LOOP
# ---------------------------------------------------------------
def run(goal: str, max_steps: int = DEFAULT_MAX_STEPS,
        dry_run: bool = True) -> str:
    """OBSERVE→THINK→ACT loop — har step event stream mein record."""
    goal = str(goal or "").strip()
    if len(goal) < 5:
        return "❌ Goal do — 'hands run fix login bug in auth.py'"
    max_steps = max(1, min(int(max_steps or DEFAULT_MAX_STEPS), ABSOLUTE_MAX))
    events = []
    plan = _plan_steps(goal, max_steps)
    for step_no, action in enumerate(plan, 1):
        event = {"step": step_no, "action": action["action"],
                 "target": action.get("target", ""),
                 "status": "planned"}
        if not dry_run and action["action"] == "edit_file":
            event["status"] = "gated"   # approval chahiye
            event["note"] = ("edit_file live execution trust gate ke peeche "
                             "hai (trust accept_edits approve=yes)")
        events.append(event)
        if action["action"] == "done":
            break
    run_rec = {"t": _now(), "goal": goal[:200], "dry_run": dry_run,
               "events": events}
    s = _load()
    s.setdefault("runs", []).append(run_rec)
    s["runs"] = s["runs"][-10:]
    _save(s)
    mode = "DRY-RUN" if dry_run else "LIVE (gated)"
    lines = [f"🖐 HANDS LOOP [{mode}] — '{goal[:70]}' "
             f"({len(events)} events):"]
    for e in events:
        lines.append(f"  {e['step']}. [{e['status']}] {e['action']} "
                     f"{e['target'][:60]}".rstrip())
        if e.get("note"):
            lines.append(f"      ⚠️ {e['note']}")
    if dry_run:
        lines.append("   Live: hands run <goal> --max N live=yes")
    return "\n".join(lines)


def _plan_steps(goal: str, max_steps: int):
    """LLM planner (JSON steps) — deterministic fallback. Budget clamp."""
    max_steps = max(1, min(int(max_steps or DEFAULT_MAX_STEPS),
                           ABSOLUTE_MAX))
    raw = _llm_plan(goal, max_steps)
    if raw:
        return raw[:max_steps]
    # fallback template: read → edit → test → done
    return [
        {"action": "read_file", "target": "(relevant files)"},
        {"action": "edit_file", "target": "(target file)"},
        {"action": "run_tests", "target": "tests/"},
        {"action": "done"},
    ][:max_steps]


def _llm_plan(goal: str, max_steps: int):
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    prompt = (f"Coding goal: {goal}\n"
              f"Plan <= {max_steps} steps. Actions allowed: read_file, "
              f"edit_file, run_tests, done. Reply ONLY JSON array of "
              f'{{"action":"...","target":"..."}} objects.')
    try:
        raw = universal_llm.ask(prompt)
        match = re.search(r"\[[\s\S]*\]", str(raw or ""))
        if not match:
            return None
        arr = json.loads(match.group(0))
        steps = []
        for item in arr[:max_steps]:
            if not isinstance(item, dict):
                continue
            action = str(item.get("action", "")).strip().casefold()
            if action in ACTIONS:
                steps.append({"action": action,
                              "target": str(item.get("target", ""))[:150]})
        return steps or None
    except Exception:
        return None


def status() -> str:
    s = _load()
    runs = s.get("runs", [])
    if not runs:
        return "Koi hands run nahi — 'hands run <goal>'."
    last = runs[-1]
    events = last.get("events", [])
    counts = {}
    for e in events:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    return (f"🖐 Last run [{last['t']}] '{last.get('goal', '?')[:60]}' — "
            f"{len(events)} events {counts}")


def handle_hands_command(text: str, raw: str = ""):
    """`hands ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    if not t.startswith("hands"):
        return None
    t = re.sub(r"^hands[\s:-]*", "", t, count=1, flags=re.I).strip()
    if t in ("", "status"):
        return status()
    max_steps = DEFAULT_MAX_STEPS
    dry = True
    m = re.search(r"--max\s+(\d+)", t)
    if m:
        max_steps = int(m.group(1))
        t = re.sub(r"--max\s+\d+", "", t).strip()
    if re.search(r"\blive\s*=\s*yes\b", t, re.I):
        dry = False
        t = re.sub(r"\blive\s*=\s*yes\b", "", t, flags=re.I).strip()
    return run(t, max_steps=max_steps, dry_run=dry)
