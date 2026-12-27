"""squirrelmail/squirrelmail integration for OKTIMAS.

squirrelmail/squirrelmail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/squirrelmail/squirrelmail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SQUIRRELMAIL_SQUIRRELMAIL_URL',)
_SQUIRRELMAIL_SQUIRRELMAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SQUIRRELMAIL_SQUIRRELMAIL_ENDPOINT = _val
        break
_SQUIRRELMAIL_SQUIRRELMAIL_AVAILABLE = bool(_SQUIRRELMAIL_SQUIRRELMAIL_ENDPOINT)
_SQUIRRELMAIL_SQUIRRELMAIL_IMPORT_ERROR = None if _SQUIRRELMAIL_SQUIRRELMAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the squirrelmail/squirrelmail adapter"
)


_logger = logging.getLogger("oktimas.squirrelmail_squirrelmail")


def is_squirrelmail_squirrelmail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SQUIRRELMAIL_SQUIRRELMAIL_AVAILABLE


def squirrelmail_squirrelmail_memory_add(text: str, namespace: str = "squirrelmail_squirrelmail") -> str:
    """Store a note in the OKTIMAS memory layer under the squirrelmail/squirrelmail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def squirrelmail_squirrelmail_memory_search(query: str, namespace: str = "squirrelmail_squirrelmail", k: int = 3) -> list:
    """Search OKTIMAS memory for squirrelmail/squirrelmail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def squirrelmail_squirrelmail_get_info() -> dict:
    """Return squirrelmail/squirrelmail integration info for discovery/registry."""
    return {
        "name": "squirrelmail/squirrelmail",
        "repo": "https://github.com/squirrelmail/squirrelmail",
        "license": "unverified",
        "kind": "adapter",
        "available": _SQUIRRELMAIL_SQUIRRELMAIL_AVAILABLE,
        "load_error": _SQUIRRELMAIL_SQUIRRELMAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_squirrelmail_squirrelmail_available",
            "squirrelmail_squirrelmail_memory_add",
            "squirrelmail_squirrelmail_memory_search",
        ],
    }


__all__ = [
    "is_squirrelmail_squirrelmail_available",
    "squirrelmail_squirrelmail_memory_add",
    "squirrelmail_squirrelmail_memory_search",
    "squirrelmail_squirrelmail_get_info",
]

if _SQUIRRELMAIL_SQUIRRELMAIL_AVAILABLE:
    _logger.info("squirrelmail/squirrelmail adapter configured")
else:
    _logger.debug("squirrelmail/squirrelmail adapter not configured")
