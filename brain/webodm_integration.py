"""WebODM integration for OKTIMAS.

WebODM (unverified) [860] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WebODM/WebODM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WEBODM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBODM_ENDPOINT = _val
        break
_WEBODM_AVAILABLE = bool(_WEBODM_ENDPOINT)
_WEBODM_IMPORT_ERROR = None if _WEBODM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WebODM adapter"
)


_logger = logging.getLogger("oktimas.webodm")


def is_webodm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBODM_AVAILABLE


def webodm_memory_add(text: str, namespace: str = "webodm") -> str:
    """Store a note in the OKTIMAS memory layer under the WebODM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webodm_memory_search(query: str, namespace: str = "webodm", k: int = 3) -> list:
    """Search OKTIMAS memory for WebODM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webodm_get_info() -> dict:
    """Return WebODM integration info for discovery/registry."""
    return {
        "name": "WebODM",
        "repo": "https://github.com/WebODM/WebODM",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEBODM_AVAILABLE,
        "load_error": _WEBODM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webodm_available",
            "webodm_memory_add",
            "webodm_memory_search",
        ],
    }


__all__ = [
    "is_webodm_available",
    "webodm_memory_add",
    "webodm_memory_search",
    "webodm_get_info",
]

if _WEBODM_AVAILABLE:
    _logger.info("WebODM adapter configured")
else:
    _logger.debug("WebODM adapter not configured")
