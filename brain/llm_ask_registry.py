"""LLM Ask tool registration (uses existing KeyManager keys)."""
from typing import Any, Dict


def call(op="check", text=""):
    from brain.llm_ask_tool import tool_llm_ask
    return tool_llm_ask(op=op, text=text)


TOOLS_LLM_ASK: Dict[str, Dict[str, Any]] = {
    "llm_ask": {"func": call,
                "desc": "Ask OKTIMAS's existing LLM keys (GROQ/GEMINI via "
                        "KeyManager, healthy-first router). Live proof: reply "
                        "'OK' received. op: check | health | ask | private | "
                        "routed | verify | route.",
                "params": ["op", "text"]}
}


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for key, spec in TOOLS_LLM_ASK.items():
        if key not in tools:
            tools[key] = spec
            added += 1
    return added
