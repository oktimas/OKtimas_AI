"""LLM Ask tool — uses OKTIMAS's existing KeyManager keys (GROQ/GEMINI/etc.).

Live call proof 2026-11-29: universal_llm.ask('Reply with exactly: OK')
returned 'OK' via the healthy-first router. This tool exposes that capability
natively with privacy modes and no new credentials.
"""
from __future__ import annotations

import json
import time
from typing import Any, Dict

_USAGE = ("llm_ask: check | health | ask <prompt> | private <prompt> | "
          "routed <prompt> | verify <prompt> | route <prompt>")


def check() -> str:
    from brain import universal_llm as u
    try:
        h = u.universal_llm.health_report()
        return "🧠 LLM ASK (existing keys)\n" + str(h)[:1500] + "\n" + _USAGE
    except Exception as exc:
        return "🧠 LLM ASK — health unavailable: " + str(exc)[:150]


def tool_llm_ask(op: str = "check", text: str = "") -> str:
    o = str(op or "check").strip().casefold()
    try:
        from brain import universal_llm as u
        llm = u.universal_llm
        if o in ("check", "status"):
            return check()
        if o == "health":
            return str(llm.health_report())[:3000]
        if not text.strip():
            return "❌ prompt do"
        t0 = time.time()
        if o == "ask":
            out = llm.ask(text)
        elif o == "private":
            out = llm.ask_private(text)
        elif o == "routed":
            out = llm.ask_routed(text)
        elif o == "verify":
            out = llm.independent_verify(text)
        elif o == "route":
            out = llm.route_for(text)
        else:
            return "❌ " + _USAGE
        elapsed = time.time() - t0
        return json.dumps({"ok": True, "op": o, "answer": str(out)[:4000],
                           "latency": round(elapsed, 3)},
                          ensure_ascii=False, indent=2)
    except Exception as exc:
        return "❌ llm_ask %s: %s: %s" % (o, type(exc).__name__, str(exc)[:200])


def handle_llm_ask_command(text: str, raw: str = ""):
    parts = str(text or "").strip().split(maxsplit=1)
    if not parts or parts[0].casefold() != "llm_ask":
        return None
    return tool_llm_ask(parts[1] if len(parts) > 1 else "check")
