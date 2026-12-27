"""lynis integration for OKTIMAS.

lynis (unverified) [1597] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CISOfy/lynis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LYNIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LYNIS_ENDPOINT = _val
        break
_LYNIS_AVAILABLE = bool(_LYNIS_ENDPOINT)
_LYNIS_IMPORT_ERROR = None if _LYNIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lynis adapter"
)


_logger = logging.getLogger("oktimas.lynis")


def is_lynis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LYNIS_AVAILABLE


def lynis_memory_add(text: str, namespace: str = "lynis") -> str:
    """Store a note in the OKTIMAS memory layer under the lynis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lynis_memory_search(query: str, namespace: str = "lynis", k: int = 3) -> list:
    """Search OKTIMAS memory for lynis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lynis_get_info() -> dict:
    """Return lynis integration info for discovery/registry."""
    return {
        "name": "lynis",
        "repo": "https://github.com/CISOfy/lynis",
        "license": "unverified",
        "kind": "adapter",
        "available": _LYNIS_AVAILABLE,
        "load_error": _LYNIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lynis_available",
            "lynis_memory_add",
            "lynis_memory_search",
        ],
    }


__all__ = [
    "is_lynis_available",
    "lynis_memory_add",
    "lynis_memory_search",
    "lynis_get_info",
]

if _LYNIS_AVAILABLE:
    _logger.info("lynis adapter configured")
else:
    _logger.debug("lynis adapter not configured")
