"""openInvest integration for OKTIMAS.

openInvest (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/longsizhuo/openinvest

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENINVEST_URL',)
_OPENINVEST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENINVEST_ENDPOINT = _val
        break
_OPENINVEST_AVAILABLE = bool(_OPENINVEST_ENDPOINT)
_OPENINVEST_IMPORT_ERROR = None if _OPENINVEST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openInvest adapter"
)


_logger = logging.getLogger("oktimas.openinvest")


def is_openinvest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENINVEST_AVAILABLE


def openinvest_memory_add(text: str, namespace: str = "openinvest") -> str:
    """Store a note in the OKTIMAS memory layer under the openInvest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openinvest_memory_search(query: str, namespace: str = "openinvest", k: int = 3) -> list:
    """Search OKTIMAS memory for openInvest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openinvest_get_info() -> dict:
    """Return openInvest integration info for discovery/registry."""
    return {
        "name": "openInvest",
        "repo": "https://github.com/longsizhuo/openinvest",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENINVEST_AVAILABLE,
        "load_error": _OPENINVEST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openinvest_available",
            "openinvest_memory_add",
            "openinvest_memory_search",
        ],
    }


__all__ = [
    "is_openinvest_available",
    "openinvest_memory_add",
    "openinvest_memory_search",
    "openinvest_get_info",
]

if _OPENINVEST_AVAILABLE:
    _logger.info("openInvest adapter configured")
else:
    _logger.debug("openInvest adapter not configured")
