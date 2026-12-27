"""openchamber integration for OKTIMAS.

openchamber (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openchamber/openchamber

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCHAMBER_URL',)
_OPENCHAMBER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCHAMBER_ENDPOINT = _val
        break
_OPENCHAMBER_AVAILABLE = bool(_OPENCHAMBER_ENDPOINT)
_OPENCHAMBER_IMPORT_ERROR = None if _OPENCHAMBER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openchamber adapter"
)


_logger = logging.getLogger("oktimas.openchamber")


def is_openchamber_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCHAMBER_AVAILABLE


def openchamber_memory_add(text: str, namespace: str = "openchamber") -> str:
    """Store a note in the OKTIMAS memory layer under the openchamber namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openchamber_memory_search(query: str, namespace: str = "openchamber", k: int = 3) -> list:
    """Search OKTIMAS memory for openchamber notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openchamber_get_info() -> dict:
    """Return openchamber integration info for discovery/registry."""
    return {
        "name": "openchamber",
        "repo": "https://github.com/openchamber/openchamber",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCHAMBER_AVAILABLE,
        "load_error": _OPENCHAMBER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openchamber_available",
            "openchamber_memory_add",
            "openchamber_memory_search",
        ],
    }


__all__ = [
    "is_openchamber_available",
    "openchamber_memory_add",
    "openchamber_memory_search",
    "openchamber_get_info",
]

if _OPENCHAMBER_AVAILABLE:
    _logger.info("openchamber adapter configured")
else:
    _logger.debug("openchamber adapter not configured")
