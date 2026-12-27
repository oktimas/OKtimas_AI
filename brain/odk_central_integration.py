"""ODK Central integration for OKTIMAS.

ODK Central (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getodk/central

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ODK_CENTRAL_URL',)
_ODK_CENTRAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ODK_CENTRAL_ENDPOINT = _val
        break
_ODK_CENTRAL_AVAILABLE = bool(_ODK_CENTRAL_ENDPOINT)
_ODK_CENTRAL_IMPORT_ERROR = None if _ODK_CENTRAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ODK Central adapter"
)


_logger = logging.getLogger("oktimas.odk_central")


def is_odk_central_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ODK_CENTRAL_AVAILABLE


def odk_central_memory_add(text: str, namespace: str = "odk_central") -> str:
    """Store a note in the OKTIMAS memory layer under the ODK Central namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def odk_central_memory_search(query: str, namespace: str = "odk_central", k: int = 3) -> list:
    """Search OKTIMAS memory for ODK Central notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def odk_central_get_info() -> dict:
    """Return ODK Central integration info for discovery/registry."""
    return {
        "name": "ODK Central",
        "repo": "https://github.com/getodk/central",
        "license": "unverified",
        "kind": "adapter",
        "available": _ODK_CENTRAL_AVAILABLE,
        "load_error": _ODK_CENTRAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_odk_central_available",
            "odk_central_memory_add",
            "odk_central_memory_search",
        ],
    }


__all__ = [
    "is_odk_central_available",
    "odk_central_memory_add",
    "odk_central_memory_search",
    "odk_central_get_info",
]

if _ODK_CENTRAL_AVAILABLE:
    _logger.info("ODK Central adapter configured")
else:
    _logger.debug("ODK Central adapter not configured")
