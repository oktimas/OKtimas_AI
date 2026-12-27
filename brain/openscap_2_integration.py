"""openscap integration for OKTIMAS.

openscap (unverified) [1580] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenSCAP/openscap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSCAP_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSCAP_2_ENDPOINT = _val
        break
_OPENSCAP_2_AVAILABLE = bool(_OPENSCAP_2_ENDPOINT)
_OPENSCAP_2_IMPORT_ERROR = None if _OPENSCAP_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openscap adapter"
)


_logger = logging.getLogger("oktimas.openscap_2")


def is_openscap_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSCAP_2_AVAILABLE


def openscap_2_memory_add(text: str, namespace: str = "openscap_2") -> str:
    """Store a note in the OKTIMAS memory layer under the openscap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openscap_2_memory_search(query: str, namespace: str = "openscap_2", k: int = 3) -> list:
    """Search OKTIMAS memory for openscap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openscap_2_get_info() -> dict:
    """Return openscap integration info for discovery/registry."""
    return {
        "name": "openscap",
        "repo": "https://github.com/OpenSCAP/openscap",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSCAP_2_AVAILABLE,
        "load_error": _OPENSCAP_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openscap_2_available",
            "openscap_2_memory_add",
            "openscap_2_memory_search",
        ],
    }


__all__ = [
    "is_openscap_2_available",
    "openscap_2_memory_add",
    "openscap_2_memory_search",
    "openscap_2_get_info",
]

if _OPENSCAP_2_AVAILABLE:
    _logger.info("openscap adapter configured")
else:
    _logger.debug("openscap adapter not configured")
