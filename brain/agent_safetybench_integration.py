"""Agent-SafetyBench integration for OKTIMAS.

Agent-SafetyBench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thu-coai/agent-safetybench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_SAFETYBENCH_URL',)
_AGENT_SAFETYBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_SAFETYBENCH_ENDPOINT = _val
        break
_AGENT_SAFETYBENCH_AVAILABLE = bool(_AGENT_SAFETYBENCH_ENDPOINT)
_AGENT_SAFETYBENCH_IMPORT_ERROR = None if _AGENT_SAFETYBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent-SafetyBench adapter"
)


_logger = logging.getLogger("oktimas.agent_safetybench")


def is_agent_safetybench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_SAFETYBENCH_AVAILABLE


def agent_safetybench_memory_add(text: str, namespace: str = "agent_safetybench") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent-SafetyBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_safetybench_memory_search(query: str, namespace: str = "agent_safetybench", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent-SafetyBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_safetybench_get_info() -> dict:
    """Return Agent-SafetyBench integration info for discovery/registry."""
    return {
        "name": "Agent-SafetyBench",
        "repo": "https://github.com/thu-coai/agent-safetybench",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_SAFETYBENCH_AVAILABLE,
        "load_error": _AGENT_SAFETYBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_safetybench_available",
            "agent_safetybench_memory_add",
            "agent_safetybench_memory_search",
        ],
    }


__all__ = [
    "is_agent_safetybench_available",
    "agent_safetybench_memory_add",
    "agent_safetybench_memory_search",
    "agent_safetybench_get_info",
]

if _AGENT_SAFETYBENCH_AVAILABLE:
    _logger.info("Agent-SafetyBench adapter configured")
else:
    _logger.debug("Agent-SafetyBench adapter not configured")
