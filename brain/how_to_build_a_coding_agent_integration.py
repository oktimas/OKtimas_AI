"""how-to-build-a-coding-agent integration for OKTIMAS.

how-to-build-a-coding-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ghuntley/how-to-build-a-coding-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOW_TO_BUILD_A_CODING_AGENT_URL',)
_HOW_TO_BUILD_A_CODING_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOW_TO_BUILD_A_CODING_AGENT_ENDPOINT = _val
        break
_HOW_TO_BUILD_A_CODING_AGENT_AVAILABLE = bool(_HOW_TO_BUILD_A_CODING_AGENT_ENDPOINT)
_HOW_TO_BUILD_A_CODING_AGENT_IMPORT_ERROR = None if _HOW_TO_BUILD_A_CODING_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the how-to-build-a-coding-agent adapter"
)


_logger = logging.getLogger("oktimas.how_to_build_a_coding_agent")


def is_how_to_build_a_coding_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOW_TO_BUILD_A_CODING_AGENT_AVAILABLE


def how_to_build_a_coding_agent_memory_add(text: str, namespace: str = "how_to_build_a_coding_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the how-to-build-a-coding-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def how_to_build_a_coding_agent_memory_search(query: str, namespace: str = "how_to_build_a_coding_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for how-to-build-a-coding-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def how_to_build_a_coding_agent_get_info() -> dict:
    """Return how-to-build-a-coding-agent integration info for discovery/registry."""
    return {
        "name": "how-to-build-a-coding-agent",
        "repo": "https://github.com/ghuntley/how-to-build-a-coding-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOW_TO_BUILD_A_CODING_AGENT_AVAILABLE,
        "load_error": _HOW_TO_BUILD_A_CODING_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_how_to_build_a_coding_agent_available",
            "how_to_build_a_coding_agent_memory_add",
            "how_to_build_a_coding_agent_memory_search",
        ],
    }


__all__ = [
    "is_how_to_build_a_coding_agent_available",
    "how_to_build_a_coding_agent_memory_add",
    "how_to_build_a_coding_agent_memory_search",
    "how_to_build_a_coding_agent_get_info",
]

if _HOW_TO_BUILD_A_CODING_AGENT_AVAILABLE:
    _logger.info("how-to-build-a-coding-agent adapter configured")
else:
    _logger.debug("how-to-build-a-coding-agent adapter not configured")
