"""opensquilla integration for OKTIMAS.

opensquilla (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tokenrhythm/opensquilla

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSQUILLA_URL',)
_OPENSQUILLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSQUILLA_ENDPOINT = _val
        break
_OPENSQUILLA_AVAILABLE = bool(_OPENSQUILLA_ENDPOINT)
_OPENSQUILLA_IMPORT_ERROR = None if _OPENSQUILLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opensquilla adapter"
)


_logger = logging.getLogger("oktimas.opensquilla")


def is_opensquilla_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSQUILLA_AVAILABLE


def opensquilla_memory_add(text: str, namespace: str = "opensquilla") -> str:
    """Store a note in the OKTIMAS memory layer under the opensquilla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensquilla_memory_search(query: str, namespace: str = "opensquilla", k: int = 3) -> list:
    """Search OKTIMAS memory for opensquilla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensquilla_get_info() -> dict:
    """Return opensquilla integration info for discovery/registry."""
    return {
        "name": "opensquilla",
        "repo": "https://github.com/tokenrhythm/opensquilla",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSQUILLA_AVAILABLE,
        "load_error": _OPENSQUILLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensquilla_available",
            "opensquilla_memory_add",
            "opensquilla_memory_search",
        ],
    }


__all__ = [
    "is_opensquilla_available",
    "opensquilla_memory_add",
    "opensquilla_memory_search",
    "opensquilla_get_info",
]

if _OPENSQUILLA_AVAILABLE:
    _logger.info("opensquilla adapter configured")
else:
    _logger.debug("opensquilla adapter not configured")
