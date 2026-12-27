"""SafeExamBrowser/seb-server integration for OKTIMAS.

SafeExamBrowser/seb-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SafeExamBrowser/seb-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAFEEXAMBROWSER_SEB_SERVER_URL',)
_SAFEEXAMBROWSER_SEB_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAFEEXAMBROWSER_SEB_SERVER_ENDPOINT = _val
        break
_SAFEEXAMBROWSER_SEB_SERVER_AVAILABLE = bool(_SAFEEXAMBROWSER_SEB_SERVER_ENDPOINT)
_SAFEEXAMBROWSER_SEB_SERVER_IMPORT_ERROR = None if _SAFEEXAMBROWSER_SEB_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SafeExamBrowser/seb-server adapter"
)


_logger = logging.getLogger("oktimas.safeexambrowser_seb_server")


def is_safeexambrowser_seb_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAFEEXAMBROWSER_SEB_SERVER_AVAILABLE


def safeexambrowser_seb_server_memory_add(text: str, namespace: str = "safeexambrowser_seb_server") -> str:
    """Store a note in the OKTIMAS memory layer under the SafeExamBrowser/seb-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safeexambrowser_seb_server_memory_search(query: str, namespace: str = "safeexambrowser_seb_server", k: int = 3) -> list:
    """Search OKTIMAS memory for SafeExamBrowser/seb-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safeexambrowser_seb_server_get_info() -> dict:
    """Return SafeExamBrowser/seb-server integration info for discovery/registry."""
    return {
        "name": "SafeExamBrowser/seb-server",
        "repo": "https://github.com/SafeExamBrowser/seb-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAFEEXAMBROWSER_SEB_SERVER_AVAILABLE,
        "load_error": _SAFEEXAMBROWSER_SEB_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_safeexambrowser_seb_server_available",
            "safeexambrowser_seb_server_memory_add",
            "safeexambrowser_seb_server_memory_search",
        ],
    }


__all__ = [
    "is_safeexambrowser_seb_server_available",
    "safeexambrowser_seb_server_memory_add",
    "safeexambrowser_seb_server_memory_search",
    "safeexambrowser_seb_server_get_info",
]

if _SAFEEXAMBROWSER_SEB_SERVER_AVAILABLE:
    _logger.info("SafeExamBrowser/seb-server adapter configured")
else:
    _logger.debug("SafeExamBrowser/seb-server adapter not configured")
