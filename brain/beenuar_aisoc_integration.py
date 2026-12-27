"""AiSOC integration for OKTIMAS.

AiSOC (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/beenuar/aisoc

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BEENUAR_AISOC_URL',)
_BEENUAR_AISOC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BEENUAR_AISOC_ENDPOINT = _val
        break
_BEENUAR_AISOC_AVAILABLE = bool(_BEENUAR_AISOC_ENDPOINT)
_BEENUAR_AISOC_IMPORT_ERROR = None if _BEENUAR_AISOC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AiSOC adapter"
)


_logger = logging.getLogger("oktimas.beenuar_aisoc")


def is_beenuar_aisoc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BEENUAR_AISOC_AVAILABLE


def beenuar_aisoc_memory_add(text: str, namespace: str = "beenuar_aisoc") -> str:
    """Store a note in the OKTIMAS memory layer under the AiSOC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def beenuar_aisoc_memory_search(query: str, namespace: str = "beenuar_aisoc", k: int = 3) -> list:
    """Search OKTIMAS memory for AiSOC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def beenuar_aisoc_get_info() -> dict:
    """Return AiSOC integration info for discovery/registry."""
    return {
        "name": "AiSOC",
        "repo": "https://github.com/beenuar/aisoc",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _BEENUAR_AISOC_AVAILABLE,
        "load_error": _BEENUAR_AISOC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_beenuar_aisoc_available",
            "beenuar_aisoc_memory_add",
            "beenuar_aisoc_memory_search",
        ],
    }


__all__ = [
    "is_beenuar_aisoc_available",
    "beenuar_aisoc_memory_add",
    "beenuar_aisoc_memory_search",
    "beenuar_aisoc_get_info",
]

if _BEENUAR_AISOC_AVAILABLE:
    _logger.info("AiSOC adapter configured")
else:
    _logger.debug("AiSOC adapter not configured")
