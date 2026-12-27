"""CloakBrowser integration for OKTIMAS.

CloakBrowser (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloakhq/cloakbrowser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLOAKBROWSER_URL',)
_CLOAKBROWSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLOAKBROWSER_ENDPOINT = _val
        break
_CLOAKBROWSER_AVAILABLE = bool(_CLOAKBROWSER_ENDPOINT)
_CLOAKBROWSER_IMPORT_ERROR = None if _CLOAKBROWSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CloakBrowser adapter"
)


_logger = logging.getLogger("oktimas.cloakbrowser")


def is_cloakbrowser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLOAKBROWSER_AVAILABLE


def cloakbrowser_memory_add(text: str, namespace: str = "cloakbrowser") -> str:
    """Store a note in the OKTIMAS memory layer under the CloakBrowser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cloakbrowser_memory_search(query: str, namespace: str = "cloakbrowser", k: int = 3) -> list:
    """Search OKTIMAS memory for CloakBrowser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cloakbrowser_get_info() -> dict:
    """Return CloakBrowser integration info for discovery/registry."""
    return {
        "name": "CloakBrowser",
        "repo": "https://github.com/cloakhq/cloakbrowser",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLOAKBROWSER_AVAILABLE,
        "load_error": _CLOAKBROWSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cloakbrowser_available",
            "cloakbrowser_memory_add",
            "cloakbrowser_memory_search",
        ],
    }


__all__ = [
    "is_cloakbrowser_available",
    "cloakbrowser_memory_add",
    "cloakbrowser_memory_search",
    "cloakbrowser_get_info",
]

if _CLOAKBROWSER_AVAILABLE:
    _logger.info("CloakBrowser adapter configured")
else:
    _logger.debug("CloakBrowser adapter not configured")
