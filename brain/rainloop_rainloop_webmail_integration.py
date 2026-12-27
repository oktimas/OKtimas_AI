"""RainLoop/rainloop-webmail integration for OKTIMAS.

RainLoop/rainloop-webmail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RainLoop/rainloop-webmail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAINLOOP_RAINLOOP_WEBMAIL_URL',)
_RAINLOOP_RAINLOOP_WEBMAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAINLOOP_RAINLOOP_WEBMAIL_ENDPOINT = _val
        break
_RAINLOOP_RAINLOOP_WEBMAIL_AVAILABLE = bool(_RAINLOOP_RAINLOOP_WEBMAIL_ENDPOINT)
_RAINLOOP_RAINLOOP_WEBMAIL_IMPORT_ERROR = None if _RAINLOOP_RAINLOOP_WEBMAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RainLoop/rainloop-webmail adapter"
)


_logger = logging.getLogger("oktimas.rainloop_rainloop_webmail")


def is_rainloop_rainloop_webmail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAINLOOP_RAINLOOP_WEBMAIL_AVAILABLE


def rainloop_rainloop_webmail_memory_add(text: str, namespace: str = "rainloop_rainloop_webmail") -> str:
    """Store a note in the OKTIMAS memory layer under the RainLoop/rainloop-webmail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rainloop_rainloop_webmail_memory_search(query: str, namespace: str = "rainloop_rainloop_webmail", k: int = 3) -> list:
    """Search OKTIMAS memory for RainLoop/rainloop-webmail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rainloop_rainloop_webmail_get_info() -> dict:
    """Return RainLoop/rainloop-webmail integration info for discovery/registry."""
    return {
        "name": "RainLoop/rainloop-webmail",
        "repo": "https://github.com/RainLoop/rainloop-webmail",
        "license": "unverified",
        "kind": "adapter",
        "available": _RAINLOOP_RAINLOOP_WEBMAIL_AVAILABLE,
        "load_error": _RAINLOOP_RAINLOOP_WEBMAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rainloop_rainloop_webmail_available",
            "rainloop_rainloop_webmail_memory_add",
            "rainloop_rainloop_webmail_memory_search",
        ],
    }


__all__ = [
    "is_rainloop_rainloop_webmail_available",
    "rainloop_rainloop_webmail_memory_add",
    "rainloop_rainloop_webmail_memory_search",
    "rainloop_rainloop_webmail_get_info",
]

if _RAINLOOP_RAINLOOP_WEBMAIL_AVAILABLE:
    _logger.info("RainLoop/rainloop-webmail adapter configured")
else:
    _logger.debug("RainLoop/rainloop-webmail adapter not configured")
