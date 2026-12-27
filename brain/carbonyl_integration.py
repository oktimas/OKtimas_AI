"""carbonyl integration for OKTIMAS.

carbonyl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fathyb/carbonyl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CARBONYL_URL',)
_CARBONYL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CARBONYL_ENDPOINT = _val
        break
_CARBONYL_AVAILABLE = bool(_CARBONYL_ENDPOINT)
_CARBONYL_IMPORT_ERROR = None if _CARBONYL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the carbonyl adapter"
)


_logger = logging.getLogger("oktimas.carbonyl")


def is_carbonyl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CARBONYL_AVAILABLE


def carbonyl_memory_add(text: str, namespace: str = "carbonyl") -> str:
    """Store a note in the OKTIMAS memory layer under the carbonyl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def carbonyl_memory_search(query: str, namespace: str = "carbonyl", k: int = 3) -> list:
    """Search OKTIMAS memory for carbonyl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def carbonyl_get_info() -> dict:
    """Return carbonyl integration info for discovery/registry."""
    return {
        "name": "carbonyl",
        "repo": "https://github.com/fathyb/carbonyl",
        "license": "unverified",
        "kind": "adapter",
        "available": _CARBONYL_AVAILABLE,
        "load_error": _CARBONYL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_carbonyl_available",
            "carbonyl_memory_add",
            "carbonyl_memory_search",
        ],
    }


__all__ = [
    "is_carbonyl_available",
    "carbonyl_memory_add",
    "carbonyl_memory_search",
    "carbonyl_get_info",
]

if _CARBONYL_AVAILABLE:
    _logger.info("carbonyl adapter configured")
else:
    _logger.debug("carbonyl adapter not configured")
