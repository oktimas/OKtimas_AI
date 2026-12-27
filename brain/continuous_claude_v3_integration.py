"""Continuous-Claude-v3 integration for OKTIMAS.

Continuous-Claude-v3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/parcadei/Continuous-Claude-v3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONTINUOUS_CLAUDE_V3_URL',)
_CONTINUOUS_CLAUDE_V3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONTINUOUS_CLAUDE_V3_ENDPOINT = _val
        break
_CONTINUOUS_CLAUDE_V3_AVAILABLE = bool(_CONTINUOUS_CLAUDE_V3_ENDPOINT)
_CONTINUOUS_CLAUDE_V3_IMPORT_ERROR = None if _CONTINUOUS_CLAUDE_V3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Continuous-Claude-v3 adapter"
)


_logger = logging.getLogger("oktimas.continuous_claude_v3")


def is_continuous_claude_v3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONTINUOUS_CLAUDE_V3_AVAILABLE


def continuous_claude_v3_memory_add(text: str, namespace: str = "continuous_claude_v3") -> str:
    """Store a note in the OKTIMAS memory layer under the Continuous-Claude-v3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def continuous_claude_v3_memory_search(query: str, namespace: str = "continuous_claude_v3", k: int = 3) -> list:
    """Search OKTIMAS memory for Continuous-Claude-v3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def continuous_claude_v3_get_info() -> dict:
    """Return Continuous-Claude-v3 integration info for discovery/registry."""
    return {
        "name": "Continuous-Claude-v3",
        "repo": "https://github.com/parcadei/Continuous-Claude-v3",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONTINUOUS_CLAUDE_V3_AVAILABLE,
        "load_error": _CONTINUOUS_CLAUDE_V3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_continuous_claude_v3_available",
            "continuous_claude_v3_memory_add",
            "continuous_claude_v3_memory_search",
        ],
    }


__all__ = [
    "is_continuous_claude_v3_available",
    "continuous_claude_v3_memory_add",
    "continuous_claude_v3_memory_search",
    "continuous_claude_v3_get_info",
]

if _CONTINUOUS_CLAUDE_V3_AVAILABLE:
    _logger.info("Continuous-Claude-v3 adapter configured")
else:
    _logger.debug("Continuous-Claude-v3 adapter not configured")
