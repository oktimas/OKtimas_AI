"""Pipecat Skills integration for OKTIMAS.

Native (not copied) adapter for the pipecat-ai/skills repository:
skill definitions and tool-call helpers usable by voice agents.

License: MIT (compatible with OKTIMAS). No upstream source copied.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _PIPECAT_SKILLS_VERSION = version("pipecat-skills")
except PackageNotFoundError:
    _PIPECAT_SKILLS_VERSION = None


def is_pipecat_skills_available() -> bool:
    """Report whether the official Pipecat Skills distribution is installed."""
    return _PIPECAT_SKILLS_VERSION is not None


def pipecat_skills_get_info() -> dict:
    """Return upstream metadata without implying a running skill runtime."""
    return {
        "name": "Pipecat Skills",
        "repo": "https://github.com/pipecat-ai/skills",
        "license": "MIT",
        "available": is_pipecat_skills_available(),
        "version": _PIPECAT_SKILLS_VERSION,
        "runtime_running": None,
        "capabilities": ["skill_register", "skill_invoke", "skill_list"],
    }


def pipecat_skills_add_memory(text: str, namespace: str = "pipecat_skills") -> str:
    """Store Pipecat Skills knowledge in OKTIMAS memory."""
    from brain import memory_layer as ml

    return ml.mem_add(f"[pipecat_skills] {text}", ns=namespace)


def pipecat_skills_search_memory(
    query: str, namespace: str = "pipecat_skills", k: int = 3
) -> list:
    """Search Pipecat Skills knowledge in OKTIMAS memory."""
    from brain import memory_layer as ml

    raw = ml.mem_search(query, ns=namespace, k=k)
    return [
        {"text": line.split(": ", 1)[-1] if ": " in line else line}
        for line in (raw or "").splitlines()
        if line.strip().startswith("M-")
    ]


def pipecat_skills_tool(
    op: str = "info", text: str = "", query: str = "",
    namespace: str = "pipecat_skills", k: int = 3,
):
    if op == "info":
        return pipecat_skills_get_info()
    if op == "add":
        return pipecat_skills_add_memory(text, namespace)
    if op == "search":
        return pipecat_skills_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = [
    "is_pipecat_skills_available",
    "pipecat_skills_get_info",
    "pipecat_skills_add_memory",
    "pipecat_skills_search_memory",
    "pipecat_skills_tool",
]
