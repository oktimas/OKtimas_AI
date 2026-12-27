"""semantica integration for OKTIMAS.

semantica (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/semantica-agi/semantica

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEMANTICA_AGI_SEMANTICA_URL',)
_SEMANTICA_AGI_SEMANTICA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEMANTICA_AGI_SEMANTICA_ENDPOINT = _val
        break
_SEMANTICA_AGI_SEMANTICA_AVAILABLE = bool(_SEMANTICA_AGI_SEMANTICA_ENDPOINT)
_SEMANTICA_AGI_SEMANTICA_IMPORT_ERROR = None if _SEMANTICA_AGI_SEMANTICA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the semantica adapter"
)


_logger = logging.getLogger("oktimas.semantica_agi_semantica")


def is_semantica_agi_semantica_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEMANTICA_AGI_SEMANTICA_AVAILABLE


def semantica_agi_semantica_memory_add(text: str, namespace: str = "semantica_agi_semantica") -> str:
    """Store a note in the OKTIMAS memory layer under the semantica namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def semantica_agi_semantica_memory_search(query: str, namespace: str = "semantica_agi_semantica", k: int = 3) -> list:
    """Search OKTIMAS memory for semantica notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def semantica_agi_semantica_get_info() -> dict:
    """Return semantica integration info for discovery/registry."""
    return {
        "name": "semantica",
        "repo": "https://github.com/semantica-agi/semantica",
        "license": "MIT",
        "kind": "adapter",
        "available": _SEMANTICA_AGI_SEMANTICA_AVAILABLE,
        "load_error": _SEMANTICA_AGI_SEMANTICA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_semantica_agi_semantica_available",
            "semantica_agi_semantica_memory_add",
            "semantica_agi_semantica_memory_search",
        ],
    }


__all__ = [
    "is_semantica_agi_semantica_available",
    "semantica_agi_semantica_memory_add",
    "semantica_agi_semantica_memory_search",
    "semantica_agi_semantica_get_info",
]

if _SEMANTICA_AGI_SEMANTICA_AVAILABLE:
    _logger.info("semantica adapter configured")
else:
    _logger.debug("semantica adapter not configured")
