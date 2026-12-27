"""openxpki/openxpki integration for OKTIMAS.

openxpki/openxpki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openxpki/openxpki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENXPKI_OPENXPKI_URL',)
_OPENXPKI_OPENXPKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENXPKI_OPENXPKI_ENDPOINT = _val
        break
_OPENXPKI_OPENXPKI_AVAILABLE = bool(_OPENXPKI_OPENXPKI_ENDPOINT)
_OPENXPKI_OPENXPKI_IMPORT_ERROR = None if _OPENXPKI_OPENXPKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openxpki/openxpki adapter"
)


_logger = logging.getLogger("oktimas.openxpki_openxpki")


def is_openxpki_openxpki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENXPKI_OPENXPKI_AVAILABLE


def openxpki_openxpki_memory_add(text: str, namespace: str = "openxpki_openxpki") -> str:
    """Store a note in the OKTIMAS memory layer under the openxpki/openxpki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openxpki_openxpki_memory_search(query: str, namespace: str = "openxpki_openxpki", k: int = 3) -> list:
    """Search OKTIMAS memory for openxpki/openxpki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openxpki_openxpki_get_info() -> dict:
    """Return openxpki/openxpki integration info for discovery/registry."""
    return {
        "name": "openxpki/openxpki",
        "repo": "https://github.com/openxpki/openxpki",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENXPKI_OPENXPKI_AVAILABLE,
        "load_error": _OPENXPKI_OPENXPKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openxpki_openxpki_available",
            "openxpki_openxpki_memory_add",
            "openxpki_openxpki_memory_search",
        ],
    }


__all__ = [
    "is_openxpki_openxpki_available",
    "openxpki_openxpki_memory_add",
    "openxpki_openxpki_memory_search",
    "openxpki_openxpki_get_info",
]

if _OPENXPKI_OPENXPKI_AVAILABLE:
    _logger.info("openxpki/openxpki adapter configured")
else:
    _logger.debug("openxpki/openxpki adapter not configured")
