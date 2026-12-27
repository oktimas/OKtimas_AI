"""CalebBell/chemicals integration for OKTIMAS.

CalebBell/chemicals (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CalebBell/chemicals

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CALEBBELL_CHEMICALS_URL',)
_CALEBBELL_CHEMICALS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CALEBBELL_CHEMICALS_ENDPOINT = _val
        break
_CALEBBELL_CHEMICALS_AVAILABLE = bool(_CALEBBELL_CHEMICALS_ENDPOINT)
_CALEBBELL_CHEMICALS_IMPORT_ERROR = None if _CALEBBELL_CHEMICALS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CalebBell/chemicals adapter"
)


_logger = logging.getLogger("oktimas.calebbell_chemicals")


def is_calebbell_chemicals_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CALEBBELL_CHEMICALS_AVAILABLE


def calebbell_chemicals_memory_add(text: str, namespace: str = "calebbell_chemicals") -> str:
    """Store a note in the OKTIMAS memory layer under the CalebBell/chemicals namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def calebbell_chemicals_memory_search(query: str, namespace: str = "calebbell_chemicals", k: int = 3) -> list:
    """Search OKTIMAS memory for CalebBell/chemicals notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def calebbell_chemicals_get_info() -> dict:
    """Return CalebBell/chemicals integration info for discovery/registry."""
    return {
        "name": "CalebBell/chemicals",
        "repo": "https://github.com/CalebBell/chemicals",
        "license": "unverified",
        "kind": "adapter",
        "available": _CALEBBELL_CHEMICALS_AVAILABLE,
        "load_error": _CALEBBELL_CHEMICALS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_calebbell_chemicals_available",
            "calebbell_chemicals_memory_add",
            "calebbell_chemicals_memory_search",
        ],
    }


__all__ = [
    "is_calebbell_chemicals_available",
    "calebbell_chemicals_memory_add",
    "calebbell_chemicals_memory_search",
    "calebbell_chemicals_get_info",
]

if _CALEBBELL_CHEMICALS_AVAILABLE:
    _logger.info("CalebBell/chemicals adapter configured")
else:
    _logger.debug("CalebBell/chemicals adapter not configured")
