"""roundcube/roundcubemail integration for OKTIMAS.

roundcube/roundcubemail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/roundcube/roundcubemail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROUNDCUBE_ROUNDCUBEMAIL_URL',)
_ROUNDCUBE_ROUNDCUBEMAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROUNDCUBE_ROUNDCUBEMAIL_ENDPOINT = _val
        break
_ROUNDCUBE_ROUNDCUBEMAIL_AVAILABLE = bool(_ROUNDCUBE_ROUNDCUBEMAIL_ENDPOINT)
_ROUNDCUBE_ROUNDCUBEMAIL_IMPORT_ERROR = None if _ROUNDCUBE_ROUNDCUBEMAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the roundcube/roundcubemail adapter"
)


_logger = logging.getLogger("oktimas.roundcube_roundcubemail")


def is_roundcube_roundcubemail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROUNDCUBE_ROUNDCUBEMAIL_AVAILABLE


def roundcube_roundcubemail_memory_add(text: str, namespace: str = "roundcube_roundcubemail") -> str:
    """Store a note in the OKTIMAS memory layer under the roundcube/roundcubemail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def roundcube_roundcubemail_memory_search(query: str, namespace: str = "roundcube_roundcubemail", k: int = 3) -> list:
    """Search OKTIMAS memory for roundcube/roundcubemail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def roundcube_roundcubemail_get_info() -> dict:
    """Return roundcube/roundcubemail integration info for discovery/registry."""
    return {
        "name": "roundcube/roundcubemail",
        "repo": "https://github.com/roundcube/roundcubemail",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROUNDCUBE_ROUNDCUBEMAIL_AVAILABLE,
        "load_error": _ROUNDCUBE_ROUNDCUBEMAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_roundcube_roundcubemail_available",
            "roundcube_roundcubemail_memory_add",
            "roundcube_roundcubemail_memory_search",
        ],
    }


__all__ = [
    "is_roundcube_roundcubemail_available",
    "roundcube_roundcubemail_memory_add",
    "roundcube_roundcubemail_memory_search",
    "roundcube_roundcubemail_get_info",
]

if _ROUNDCUBE_ROUNDCUBEMAIL_AVAILABLE:
    _logger.info("roundcube/roundcubemail adapter configured")
else:
    _logger.debug("roundcube/roundcubemail adapter not configured")
