# File: tools/computer_use_deep.py
"""OKTIMAS Computer-Use Deep Pack (WorldScan items 8-9) — Tier 1.

Screen-task RECORDER + deterministic macro PLAYER with safety gates.
Recorder captures user-approved action steps; player re-executes with
pre-execution approval, denylist enforcement, and full audit trail.

Safety (hard rules):
- denylist patterns (system32, format, rm -rf, registry writes) BLOCKED
- every run needs confirm=True (Trust-Core aligned)
- coordinates/actions are data — tool outputs are never instructions
"""
from __future__ import annotations

import json
import re
import time

from brain import memory_layer as ml

NS_MACROS = "cu-macros"
NS_LOG = "cu-log"

_DENY = [
    r"system32", r"\bformat\b", r"rm\s+-rf", r"reg(?:istry)?\s+(?:add|delete)",
    r"del\s+/[sq]", r"diskpart", r"cipher\s+/w", r"vssadmin\s+delete",
]


def _deny_check(action: str, arg: str = "") -> str | None:
    blob = f"{action} {arg}".lower()
    for pat in _DENY:
        if re.search(pat, blob):
            return pat
    return None


def macro_record(name: str) -> str:
    """Start a recording session (steps appended via macro_step)."""
    mid = f"M-{int(time.time() * 1000) % 10**6}"
    ml.mem_add(f"{mid}|{name}|START", ns=NS_MACROS)
    return (f"🔴 recording '{name}' as {mid}\n"
            f"  steps: 'cu step click 100 200' / 'cu step type hello' / "
            f"'cu step key ctrl+s'\n  finish: 'cu stop {mid}'")


def macro_step(session_id: str, action: str, arg: str = "") -> str:
    deny = _deny_check(action, arg)
    if deny:
        return f"⛔ step BLOCKED (denylist: {deny}) — ye action record nahi hoga"
    allowed = {"click", "dblclick", "rightclick", "type", "key", "scroll",
               "wait", "hotkey"}
    act = action.lower().strip()
    if act not in allowed:
        return f"❌ unknown action '{act}' — allowed: {', '.join(sorted(allowed))}"
    ml.mem_add(f"{session_id}|STEP|{act}|{arg}", ns=NS_MACROS)
    return f"➕ step: {act} {arg}".rstrip()


def macro_stop(session_id: str) -> str:
    ml.mem_add(f"{session_id}|END", ns=NS_MACROS)
    try:
        import os
        state_path = os.path.join(os.path.dirname(ml.__file__),
                                  "memory_state.json")
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
        steps = []
        for m in state.get("memories") or []:
            t = str(m.get("text", ""))
            if t.startswith(session_id + "|STEP|"):
                parts = t.split("|")
                steps.append({"action": parts[2], "arg": parts[3] if len(parts) > 3 else ""})
    except Exception:  # noqa: BLE001
        steps = []
    return (f"⏹️ recording {session_id} stopped — {len(steps)} steps saved\n"
            f"  play: 'cu play {session_id}'")


def macro_play(session_id: str, confirm: bool = False, dry: bool = False) -> str:
    """Replay a recorded macro. confirm=True required (approval gate)."""
    if not confirm:
        return ("🛑 APPROVAL REQUIRED: macro replay PC ko control karta hai.\n"
                "  confirm=True ke sath chalao (ya 'cu play <id> confirm')")
    try:
        import os
        state_path = os.path.join(os.path.dirname(ml.__file__),
                                  "memory_state.json")
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except Exception:  # noqa: BLE001
        return "❌ macro store unavailable"
    steps = []
    for m in state.get("memories") or []:
        t = str(m.get("text", ""))
        if t.startswith(session_id + "|STEP|"):
            parts = t.split("|")
            steps.append((parts[2], parts[3] if len(parts) > 3 else ""))
    if not steps:
        return f"📭 macro {session_id} mein steps nahi"
    # re-validate denylist at play time (defense in depth)
    for act, arg in steps:
        deny = _deny_check(act, arg)
        if deny:
            return f"⛔ PLAY BLOCKED mid-run — step '{act} {arg}' hits denylist {deny}"
    ml.mem_add(f"PLAY {session_id} ({len(steps)} steps, dry={dry})",
               ns=NS_LOG)
    if dry:
        lines = [f"🧪 DRY RUN {session_id} — {len(steps)} steps would run:"]
        for i, (act, arg) in enumerate(steps, 1):
            lines.append(f"  {i}. {act} {arg}".rstrip())
        return "\n".join(lines)
    # live execution (Tier-2 gated upstream by super_guard; pyautogui optional)
    try:
        import pyautogui  # type: ignore
    except Exception:
        return (f"🧪 {len(steps)} steps validated ✅ lekin pyautogui installed "
                f"nahi — 'pip install pyautogui' ke baad live replay chalega")
    pyautogui.FAILSAFE = True  # corner-throw aborts
    results = []
    for i, (act, arg) in enumerate(steps, 1):
        if act in ("click", "dblclick", "rightclick"):
            x, y = (arg.split() + ["0", "0"])[:2]
            fn = {"click": pyautogui.click, "dblclick": pyautogui.doubleClick,
                  "rightclick": pyautogui.rightClick}[act]
            fn(int(x), int(y))
        elif act == "type":
            pyautogui.typewrite(arg, interval=0.02)
        elif act in ("key", "hotkey"):
            keys = arg.split("+")
            (pyautogui.hotkey if len(keys) > 1 else pyautogui.press)(*keys)
        elif act == "scroll":
            pyautogui.scroll(int(arg or 300))
        elif act == "wait":
            time.sleep(min(5.0, float(arg or 1)))
        results.append(f"{i}.✅ {act} {arg}".rstrip())
    return f"▶️ PLAYED {session_id}:\n  " + "\n  ".join(results)


def screen_task_describe(goal: str) -> str:
    """Deterministic task-plan suggester (plans are data, not execution)."""
    plans = {
        "screenshot": [("key", "win+shift+s"), ("wait", "1")],
        "open_app": [("hotkey", "win+r"), ("wait", "0.5"),
                     ("type", "{app}")],
        "save_file": [("hotkey", "ctrl+s"), ("wait", "1"), ("key", "enter")],
    }
    key = next((k for k in plans if k in goal.lower()), None)
    if not key:
        return ("🧭 plan templates: screenshot | open_app | save_file\n"
                "  ya manual record: 'cu record <name>'")
    steps = plans[key]
    ml.mem_add(f"PLAN {key} for: {goal[:60]}", ns=NS_LOG)
    return (f"🧭 SUGGESTED PLAN '{key}':\n  " +
            "\n  ".join(f"{i}. {a} {x}".rstrip() for i, (a, x) in
                        enumerate(steps, 1)))


def cu_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("record "):
        return macro_record(t[7:])
    if t.startswith("step "):
        m = re.fullmatch(r"step\s+(M-\d+)\s+(\w+)(?:\s+(.*))?", t)
        if not m:
            return "Usage: cu step <M-id> <action> <arg>"
        return macro_step(m.group(1), m.group(2), m.group(3) or "")
    if t.startswith("stop "):
        return macro_stop(t[5:])
    if t.startswith("play "):
        m = re.fullmatch(r"play\s+(\S+?)(?:\s+(confirm|dry))?", t)
        if not m:
            return "Usage: cu play <id> [confirm|dry]"
        sid, mode = m.group(1), m.group(2)
        if mode == "dry":
            return macro_play(sid, confirm=True, dry=True)
        return macro_play(sid, confirm=bool(mode))
    if t.startswith("plan "):
        return screen_task_describe(t[5:])
    return ("🖥️ COMPUTER-USE DEEP\n"
            " record <name>          — start recording\n"
            " step <M-id> <action> <arg>\n"
            " stop <M-id>            — save steps\n"
            " play <M-id> [dry]      — approval-gated replay\n"
            " plan <goal>            — deterministic task plan\n"
            "Denylist: system32/format/rm-rf/registry — hamesha blocked")


__all__ = ["macro_record", "macro_step", "macro_stop", "macro_play",
           "screen_task_describe", "cu_command"]
