"""OrangeHRM integration for OKTIMAS.

OrangeHRM (unverified) [766] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/orangehrm/orangehrm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ORANGEHRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORANGEHRM_ENDPOINT = _val
        break
_ORANGEHRM_AVAILABLE = bool(_ORANGEHRM_ENDPOINT)
_ORANGEHRM_IMPORT_ERROR = None if _ORANGEHRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OrangeHRM adapter"
)


_logger = logging.getLogger("oktimas.orangehrm")


def is_orangehrm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORANGEHRM_AVAILABLE


def orangehrm_memory_add(text: str, namespace: str = "orangehrm") -> str:
    """Store a note in the OKTIMAS memory layer under the OrangeHRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orangehrm_memory_search(query: str, namespace: str = "orangehrm", k: int = 3) -> list:
    """Search OKTIMAS memory for OrangeHRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orangehrm_get_info() -> dict:
    """Return OrangeHRM integration info for discovery/registry."""
    return {
        "name": "OrangeHRM",
        "repo": "https://github.com/orangehrm/orangehrm",
        "license": "unverified",
        "kind": "adapter",
        "available": _ORANGEHRM_AVAILABLE,
        "load_error": _ORANGEHRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orangehrm_available",
            "orangehrm_memory_add",
            "orangehrm_memory_search",
        ],
    }


__all__ = [
    "is_orangehrm_available",
    "orangehrm_memory_add",
    "orangehrm_memory_search",
    "orangehrm_get_info",
]

if _ORANGEHRM_AVAILABLE:
    _logger.info("OrangeHRM adapter configured")
else:
    _logger.debug("OrangeHRM adapter not configured")
