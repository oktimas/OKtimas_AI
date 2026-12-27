"""Vision Layer — screen understanding agents for OKTIMAS.

Feature sources adopted (patterns, house impl):
    - microsoft/OmniParser (screen parse → structured elements)
    - bytedance/UI-TARS-desktop (GUI agent with screenshot reasoning)
    - simular-ai/Agent-S (agent computer interface)
    - trycua/cua (computer use actions)
    - AmberSahdev/Open-Interface (NL → GUI commands)

Unified pattern: SCREEN → STRUCTURED ELEMENTS → NL ACTION MAP.
OKTIMAS fit: pc_controller screenshots + OCR already exist; this layer
adds element-typed parse + action suggestion (click/type/shortcut).

Commands (via handle_vision_command, `vision ...`):
    vision parse                  — screen → typed elements (buttons/inputs/text)
    vision suggest "<goal>"       — goal → suggested GUI actions
    vision actions                — available actions on active window
"""

from __future__ import annotations

import re


# ---------------------------------------------------------------
# SCREEN PARSE — typed elements
# ---------------------------------------------------------------
def parse_screen(ocr_text: str = "") -> str:
    """OCR text → typed interactive elements (OmniParser style).

    Types: button | input | link | menu | text — layout-ordered.
    """
    text = str(ocr_text or "").strip()
    if not text:
        try:
            from brain.pc_controller import pc
            text = pc.ocr() if hasattr(pc, "ocr") else ""
        except Exception:
            text = ""
    if not text or len(text) < 5:
        return "❌ Screen text nahi mila — OCR pehle chalao ('pc read')"
    elements = _classify_lines(text)
    if not elements:
        return "❌ Koi interactive element detect nahi hua."
    lines = [f"🖥 VISION PARSE — {len(elements)} elements:"]
    for i, e in enumerate(elements, 1):
        lines.append(f"  [{i}] ({e['type']}) {e['label'][:70]}")
    lines.append("   Suggest: vision suggest \"<goal>\"")
    return "\n".join(lines)


def _classify_lines(text: str):
    """Line-wise classification using UI keywords."""
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if len(line) < 2 or len(line) > 120:
            continue
        low = line.casefold()
        if re.search(r"\b(button|ok|cancel|save|submit|sign in|sign up|"
                     r"login|logout|apply|next|back|done|search)\b", low):
            out.append({"type": "button", "label": line})
        elif re.match(r"^[\w\s.'@-]{2,40}[:：]\s*$", line) or \
                "email" in low or "password" in low or "username" in low or \
                "search" in low:
            out.append({"type": "input", "label": line})
        elif low.startswith(("http", "www.")) or "click here" in low or \
                "read more" in low:
            out.append({"type": "link", "label": line})
        elif re.search(r"\b(file|edit|view|help|settings|menu|tools)\b", low):
            out.append({"type": "menu", "label": line})
        elif len(line.split()) >= 4:
            out.append({"type": "text", "label": line})
        if len(out) >= 40:
            break
    return out


# ---------------------------------------------------------------
# ACTION SUGGESTION — goal → GUI steps
# ---------------------------------------------------------------
_ACTION_RULES = [
    (re.compile(r"\b(log\s?in|sign\s?in)\b", re.I),
     ["Find username/email input → click it",
      "Find password input → click + type password",
      "Find 'Sign in' button → click"]),
    (re.compile(r"\bsearch\b", re.I),
     ["Find search input → click", "Type query", "Press Enter"]),
    (re.compile(r"\b(save|submit|apply)\b", re.I),
     ["Fill required inputs", "Find 'Save/Submit' button → click"]),
    (re.compile(r"\b(open|launch)\b", re.I),
     ["Identify target app/window", "Focus it (pc focus)",
      "Interact with main control"]),
    (re.compile(r"\b(download|export)\b", re.I),
     ["Find 'Download/Export' button → click",
      "Choose format if menu appears", "Confirm save dialog"]),
    (re.compile(r"\b(close|exit|quit)\b", re.I),
     ["Find X/close control or Alt+F4", "Confirm if dialog appears"]),
]


def suggest_actions(goal: str) -> str:
    """NL goal → ordered GUI action plan (UI-TARS style reasoning)."""
    goal = str(goal or "").strip()
    if len(goal) < 4:
        return "❌ Goal do — 'vision suggest login to gmail'"
    matched = None
    for rx, plan in _ACTION_RULES:
        if rx.search(goal):
            matched = plan
            break
    if matched is None:
        matched = [
            "Parse screen (vision parse)",
            f"Locate control relevant to: {goal[:60]}",
            "Execute primary action (click/type)",
            "Verify result (vision parse again)",
        ]
    lines = [f"🎯 ACTION PLAN for '{goal[:70]}':"]
    for i, step in enumerate(matched, 1):
        lines.append(f"  {i}. {step}")
    lines.append("   Execute: pc click/type/scroll commands "
                 "(safety gates apply)")
    return "\n".join(lines)


def available_actions() -> str:
    """Static capability list (cua pattern)."""
    return ("🎮 AVAILABLE GUI ACTIONS:\n"
            "  click <element>      — left click\n"
            "  type <text>          — keyboard input\n"
            "  scroll <amount>      — wheel\n"
            "  hotkey <combo>       — ctrl+s etc\n"
            "  focus <window>       — window switch\n"
            "  screenshot           — capture\n"
            "  read                 — OCR screen text")


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_vision_command(text: str, raw: str = ""):
    """`vision ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts or parts[0] != "vision":
        return None
    rest = parts[1] if len(parts) > 1 else ""
    sub, _, body = rest.partition(" ")
    sub = sub.casefold()
    if sub == "parse":
        return parse_screen(body.strip())
    if sub == "suggest":
        return suggest_actions(body.strip())
    if sub == "actions":
        return available_actions()
    return ("❌ vision commands: parse | suggest \"<goal>\" | actions")
