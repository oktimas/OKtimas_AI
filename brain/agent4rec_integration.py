"""Agent4Rec integration for OKTIMAS.

Agent4Rec (MIT) [47] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LehengTHU/Agent4Rec

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT4REC_URL',)
_AGENT4REC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT4REC_ENDPOINT = _val
        break
_AGENT4REC_AVAILABLE = bool(_AGENT4REC_ENDPOINT)
_AGENT4REC_IMPORT_ERROR = None if _AGENT4REC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent4Rec adapter"
)


_logger = logging.getLogger("oktimas.agent4rec")


def is_agent4rec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT4REC_AVAILABLE


def agent4rec_memory_add(text: str, namespace: str = "agent4rec") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent4Rec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent4rec_memory_search(query: str, namespace: str = "agent4rec", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent4Rec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent4rec_get_info() -> dict:
    """Return Agent4Rec integration info for discovery/registry."""
    return {
        "name": "Agent4Rec",
        "repo": "https://github.com/LehengTHU/Agent4Rec",
        "license": "MIT",
        "kind": "adapter",
        "available": _AGENT4REC_AVAILABLE,
        "load_error": _AGENT4REC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent4rec_available",
            "agent4rec_memory_add",
            "agent4rec_memory_search",
        ],
    }


__all__ = [
    "is_agent4rec_available",
    "agent4rec_memory_add",
    "agent4rec_memory_search",
    "agent4rec_get_info",
]

if _AGENT4REC_AVAILABLE:
    _logger.info("Agent4Rec adapter configured")
else:
    _logger.debug("Agent4Rec adapter not configured")
