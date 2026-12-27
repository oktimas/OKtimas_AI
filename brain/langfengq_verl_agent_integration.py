"""langfengQ/verl-agent integration for OKTIMAS.

langfengQ/verl-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langfengq/verl-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGFENGQ_VERL_AGENT_URL',)
_LANGFENGQ_VERL_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGFENGQ_VERL_AGENT_ENDPOINT = _val
        break
_LANGFENGQ_VERL_AGENT_AVAILABLE = bool(_LANGFENGQ_VERL_AGENT_ENDPOINT)
_LANGFENGQ_VERL_AGENT_IMPORT_ERROR = None if _LANGFENGQ_VERL_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the langfengQ/verl-agent adapter"
)


_logger = logging.getLogger("oktimas.langfengq_verl_agent")


def is_langfengq_verl_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGFENGQ_VERL_AGENT_AVAILABLE


def langfengq_verl_agent_memory_add(text: str, namespace: str = "langfengq_verl_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the langfengQ/verl-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langfengq_verl_agent_memory_search(query: str, namespace: str = "langfengq_verl_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for langfengQ/verl-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langfengq_verl_agent_get_info() -> dict:
    """Return langfengQ/verl-agent integration info for discovery/registry."""
    return {
        "name": "langfengQ/verl-agent",
        "repo": "https://github.com/langfengq/verl-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGFENGQ_VERL_AGENT_AVAILABLE,
        "load_error": _LANGFENGQ_VERL_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langfengq_verl_agent_available",
            "langfengq_verl_agent_memory_add",
            "langfengq_verl_agent_memory_search",
        ],
    }


__all__ = [
    "is_langfengq_verl_agent_available",
    "langfengq_verl_agent_memory_add",
    "langfengq_verl_agent_memory_search",
    "langfengq_verl_agent_get_info",
]

if _LANGFENGQ_VERL_AGENT_AVAILABLE:
    _logger.info("langfengQ/verl-agent adapter configured")
else:
    _logger.debug("langfengQ/verl-agent adapter not configured")
