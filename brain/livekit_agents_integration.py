"""LiveKit Agents integration for OKTIMAS.

Provides select LiveKit Agents capabilities integrated into the OKTIMAS framework.
LiveKit Agents are real-time AI agents for voice/video.

License: Apache 2.0 (compatible with OKTIMAS)
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _LIVEKIT_VERSION = version("livekit-agents")
except PackageNotFoundError:
    _LIVEKIT_VERSION = None


def is_livekit_agents_available() -> bool:
    """Report whether the official LiveKit Agents distribution is installed."""
    return _LIVEKIT_VERSION is not None


def livekit_agents_get_info() -> dict:
    """Return upstream metadata and distinguish SDK install from server reachability."""
    return {
        "name": "LiveKit Agents",
        "repo": "https://github.com/livekit/agents",
        "license": "Apache-2.0",
        "available": is_livekit_agents_available(),
        "version": _LIVEKIT_VERSION,
        "server_reachable": None,
        "capabilities": ["memory_add", "memory_search"],
    }


def livekit_agents_add_memory(text: str, namespace: str = "livekit_agents") -> str:
    """Store LiveKit-related knowledge in OKTIMAS memory."""
    from brain import memory_layer as ml

    return ml.mem_add(f"[livekit_agents] {text}", ns=namespace)


def livekit_agents_search_memory(
    query: str, namespace: str = "livekit_agents", k: int = 3
) -> list:
    """Search LiveKit-related knowledge in OKTIMAS memory."""
    from brain import memory_layer as ml

    raw = ml.mem_search(query, ns=namespace, k=k)
    return [
        {"text": line.split(": ", 1)[-1] if ": " in line else line}
        for line in (raw or "").splitlines()
        if line.strip().startswith("M-")
    ]


def livekit_agents_tool(
    op: str = "info", text: str = "", query: str = "",
    namespace: str = "livekit_agents", k: int = 3,
):
    if op == "info":
        return livekit_agents_get_info()
    if op == "add":
        return livekit_agents_add_memory(text, namespace)
    if op == "search":
        return livekit_agents_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = [
    "is_livekit_agents_available",
    "livekit_agents_get_info",
    "livekit_agents_add_memory",
    "livekit_agents_search_memory",
    "livekit_agents_tool",
]
