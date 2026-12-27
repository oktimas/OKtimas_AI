"""Science batch tool registration (21 repos, stdlib-only house ports)."""
from typing import Any, Dict


def make(name):
    def call(op="run", text="", payload=""):
        from brain.science_batch import tool_science
        return tool_science(op=op, text=text, repo=name, payload=payload)
    call.__name__ = "tool_" + name
    return call


TOOLS_SCIENCE: Dict[str, Dict[str, Any]] = {}
try:
    from brain.science_batch import REPOS
    for _name in REPOS:
        TOOLS_SCIENCE[_name] = {
            "func": make(_name),
            "desc": _name + " native port (science_batch, stdlib-only/offline): "
                    "op=run with text/payload. Local deterministic output.",
            "params": ["op", "text", "payload"],
        }
    TOOLS_SCIENCE["science"] = {
        "func": lambda op="check", text="", payload="": __import__(
            "brain.science_batch", fromlist=["tool_science"]).tool_science(
                op=op, text=text, payload=payload),
        "desc": "Science batch umbrella: check | repos | catalog | run <repo> <text>.",
        "params": ["op", "text", "payload"],
    }
except Exception:
    pass


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for key, spec in TOOLS_SCIENCE.items():
        if key not in tools:
            tools[key] = spec
            added += 1
    return added
