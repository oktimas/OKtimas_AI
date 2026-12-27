"""loopgpt integration for OKTIMAS.

loopgpt (unverified) [31] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vitalops/openvibe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENVIBE_URL',)
_OPENVIBE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVIBE_ENDPOINT = _val
        break
_OPENVIBE_AVAILABLE = bool(_OPENVIBE_ENDPOINT)
_OPENVIBE_IMPORT_ERROR = None if _OPENVIBE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the loopgpt adapter"
)


_logger = logging.getLogger("oktimas.openvibe")


def is_openvibe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVIBE_AVAILABLE


def openvibe_memory_add(text: str, namespace: str = "openvibe") -> str:
    """Store a note in the OKTIMAS memory layer under the loopgpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvibe_memory_search(query: str, namespace: str = "openvibe", k: int = 3) -> list:
    """Search OKTIMAS memory for loopgpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvibe_get_info() -> dict:
    """Return loopgpt integration info for discovery/registry."""
    return {
        "name": "loopgpt",
        "repo": "https://github.com/vitalops/openvibe",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENVIBE_AVAILABLE,
        "load_error": _OPENVIBE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvibe_available",
            "openvibe_memory_add",
            "openvibe_memory_search",
        ],
    }


__all__ = [
    "is_openvibe_available",
    "openvibe_memory_add",
    "openvibe_memory_search",
    "openvibe_get_info",
]

if _OPENVIBE_AVAILABLE:
    _logger.info("loopgpt adapter configured")
else:
    _logger.debug("loopgpt adapter not configured")
