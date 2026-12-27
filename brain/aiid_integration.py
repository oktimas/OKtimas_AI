"""responsible-ai-collaborative/aiid integration for OKTIMAS.

responsible-ai-collaborative/aiid (NOASSERTION) [1660] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/responsible-ai-collaborative/aiid

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIID_URL',)
_AIID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIID_ENDPOINT = _val
        break
_AIID_AVAILABLE = bool(_AIID_ENDPOINT)
_AIID_IMPORT_ERROR = None if _AIID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the responsible-ai-collaborative/aiid adapter"
)


_logger = logging.getLogger("oktimas.aiid")


def is_aiid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIID_AVAILABLE


def aiid_memory_add(text: str, namespace: str = "aiid") -> str:
    """Store a note in the OKTIMAS memory layer under the responsible-ai-collaborative/aiid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aiid_memory_search(query: str, namespace: str = "aiid", k: int = 3) -> list:
    """Search OKTIMAS memory for responsible-ai-collaborative/aiid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aiid_get_info() -> dict:
    """Return responsible-ai-collaborative/aiid integration info for discovery/registry."""
    return {
        "name": "responsible-ai-collaborative/aiid",
        "repo": "https://github.com/responsible-ai-collaborative/aiid",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _AIID_AVAILABLE,
        "load_error": _AIID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aiid_available",
            "aiid_memory_add",
            "aiid_memory_search",
        ],
    }


__all__ = [
    "is_aiid_available",
    "aiid_memory_add",
    "aiid_memory_search",
    "aiid_get_info",
]

if _AIID_AVAILABLE:
    _logger.info("responsible-ai-collaborative/aiid adapter configured")
else:
    _logger.debug("responsible-ai-collaborative/aiid adapter not configured")
