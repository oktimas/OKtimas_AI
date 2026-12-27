"""AiSOC integration for OKTIMAS.

AiSOC (AGPL-3.0) [12] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/beenuar/AiSOC

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AISOC_I_URL',)
_AISOC_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AISOC_I_ENDPOINT = _val
        break
_AISOC_I_AVAILABLE = bool(_AISOC_I_ENDPOINT)
_AISOC_I_IMPORT_ERROR = None if _AISOC_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AiSOC adapter"
)


_logger = logging.getLogger("oktimas.aisoc_i")


def is_aisoc_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AISOC_I_AVAILABLE


def aisoc_i_memory_add(text: str, namespace: str = "aisoc_i") -> str:
    """Store a note in the OKTIMAS memory layer under the AiSOC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aisoc_i_memory_search(query: str, namespace: str = "aisoc_i", k: int = 3) -> list:
    """Search OKTIMAS memory for AiSOC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aisoc_i_get_info() -> dict:
    """Return AiSOC integration info for discovery/registry."""
    return {
        "name": "AiSOC",
        "repo": "https://github.com/beenuar/AiSOC",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _AISOC_I_AVAILABLE,
        "load_error": _AISOC_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aisoc_i_available",
            "aisoc_i_memory_add",
            "aisoc_i_memory_search",
        ],
    }


__all__ = [
    "is_aisoc_i_available",
    "aisoc_i_memory_add",
    "aisoc_i_memory_search",
    "aisoc_i_get_info",
]

if _AISOC_I_AVAILABLE:
    _logger.info("AiSOC adapter configured")
else:
    _logger.debug("AiSOC adapter not configured")
