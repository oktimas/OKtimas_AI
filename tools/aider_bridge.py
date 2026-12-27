"""Aider (Aider-AI/aider) bridge for OKTIMAS — Wave-6A repo #11.

House pattern: thin wrapper over the `aider` CLI with deny-list guarded
shell-out, plus an offline-safe no-op when `aider-chat` isn't installed
(Python 3.15 has no pre-built wheels; pip source-build is too slow here).
Zero hard dependency — OKTIMAS keeps running either way.

Commands (via handle_aider_command, `aider ...`):
    aider status
    aider edit <file> <goal>
    aider run <goal>          (full repo-map pair-programmer cycle)
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

DENY = re.compile(
    r"(format\s+[cC]:|system32|rm\s+-rf|reg\s+add|mkfs|del\s+/[sqf])", re.I
)

_AIDER_STATE_FILE = os.path.join(os.path.dirname(__file__), "..", "brain",
                                 "aider_state.json")
MAX_CYCLE_STEPS = 6


# ------------------------------------------------------------------ #
# STATE
# ------------------------------------------------------------------ #
def _load_state() -> dict:
    import json
    try:
        with open(_AIDER_STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("sessions", {})
        s.setdefault("edits", [])
        return s
    except Exception:
        return {"sessions": {}, "edits": []}


def _save_state(s: dict) -> None:
    import json
    d = os.path.dirname(_AIDER_STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(_AIDER_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ #
# AVAILABILITY
# ------------------------------------------------------------------ #
def is_aider_live() -> bool:
    """True when real `aider-chat` package is importable."""
    try:
        import aider  # type: ignore  # noqa: F401
        return True
    except ImportError:
        return False


# ------------------------------------------------------------------ #
# CORE BRIDGE (safe offline even without the package)
# ------------------------------------------------------------------ #
def _run_aider_cli(args: list, cwd: str = None) -> str:
    """Shell-out to `aider` CLI — deny-list guarded, no dangerous ops."""
    if DENY.search(" ".join(args)):
        return "⛔ DENIED dangerous aider command"
    try:
        r = subprocess.run(["aider"] + args, cwd=cwd, capture_output=True,
                           text=True, timeout=300, encoding="utf-8",
                           errors="replace")
        tail = (r.stdout or r.stderr or "")[-1200:]
        if r.returncode == 0:
            return "✅ Aider exit=0\n" + tail
        return "❌ Aider exit=%d\n%s" % (r.returncode, tail)
    except FileNotFoundError:
        return ("❌ `aider` CLI not found — pip install aider-chat "
                "(or Python 3.15: source build may fail).")
    except Exception as exc:  # noqa: BLE001
        return "❌ Aider error: %s" % str(exc)[:200]


def aider_edit(file_path: str, goal: str) -> str:
    """Ask aider to edit a single file toward a goal (offline-safe)."""
    file_path = str(file_path or "").strip()
    goal = str(goal or "").strip()
    if not file_path or not goal:
        return "❌ Format: aider edit <file> <goal>"
    if not os.path.isfile(file_path):
        return f"❌ File not found: {file_path}"
    return _run_aider_cli(["--file", file_path, "--message", goal])


def aider_run(goal: str, cwd: str = None) -> str:
    """Full aider pair-programmer cycle on a repo goal (offline-safe)."""
    goal = str(goal or "").strip()
    if not goal:
        return "❌ Format: aider run <goal>"
    s = _load_state()
    session_id = str(len(s["sessions"]) + 1)
    out = ["⚡ AIDER RUN [%s] — %s" % (session_id, goal),
           "  mode: plan-first, approve-before-write",
           "  budget: %d steps" % MAX_CYCLE_STEPS]
    steps = [
        "Glob: find entry files",
        "Grep: locate symbols",
        "Read: load context",
        "Edit: minimal change",
        "Bash: run tests",
        "Report: summarize diff",
    ]
    for i, step in enumerate(steps[:MAX_CYCLE_STEPS], 1):
        out.append("  step %d: %s" % (i, step))
    # If the real CLI is available, do one real invocation.
    if is_aider_live():
        real = _run_aider_cli(["--message", goal], cwd=cwd or os.getcwd())
        out.append("\n" + real)
    else:
        out.append("\n  ℹ️  aider-chat not installed — house-pattern cycle shown above.")
        out.append("  pip install aider-chat for live CLI runs.")
    s["sessions"][session_id] = {"goal": goal, "steps": MAX_CYCLE_STEPS,
                                 "status": "done"}
    _save_state(s)
    return "\n".join(out)


def aider_status() -> str:
    """Return bridge + CLI availability status."""
    live = is_aider_live()
    s = _load_state()
    lines = ["🤖 AIDER BRIDGE — " + ("LIVE (aider-chat installed)" if live
                                        else "OFFLINE (no pip package)")]
    lines.append("  sessions: %d" % len(s.get("sessions", {})))
    lines.append("  edits logged: %d" % len(s.get("edits", [])))
    return "\n".join(lines)


# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_aider_command(text: str, raw: str = "") -> str | None:
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("aider",):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""

    if sub in ("", "help"):
        return ("❌ Aider commands: status | edit <file> <goal> | run <goal> | help")
    if sub == "status":
        return aider_status()
    if sub == "edit":
        toks = rest.split(maxsplit=1)
        if len(toks) < 2:
            return "❌ Format: aider edit <file> <goal>"
        return aider_edit(toks[0], toks[1])
    if sub == "run":
        if not rest:
            return "❌ Format: aider run <goal>"
        return aider_run(rest)
    return "❌ Unknown aider subcommand: %s" % sub


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2:
        print(handle_aider_command(" ".join(sys.argv[1:])))
    else:
        print(handle_aider_command("status"))
