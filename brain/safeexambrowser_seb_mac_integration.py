"""SafeExamBrowser/seb-mac integration for OKTIMAS.

SafeExamBrowser/seb-mac (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SafeExamBrowser/seb-mac

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAFEEXAMBROWSER_SEB_MAC_URL',)
_SAFEEXAMBROWSER_SEB_MAC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAFEEXAMBROWSER_SEB_MAC_ENDPOINT = _val
        break
_SAFEEXAMBROWSER_SEB_MAC_AVAILABLE = bool(_SAFEEXAMBROWSER_SEB_MAC_ENDPOINT)
_SAFEEXAMBROWSER_SEB_MAC_IMPORT_ERROR = None if _SAFEEXAMBROWSER_SEB_MAC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SafeExamBrowser/seb-mac adapter"
)


_logger = logging.getLogger("oktimas.safeexambrowser_seb_mac")


def is_safeexambrowser_seb_mac_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAFEEXAMBROWSER_SEB_MAC_AVAILABLE


def safeexambrowser_seb_mac_memory_add(text: str, namespace: str = "safeexambrowser_seb_mac") -> str:
    """Store a note in the OKTIMAS memory layer under the SafeExamBrowser/seb-mac namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safeexambrowser_seb_mac_memory_search(query: str, namespace: str = "safeexambrowser_seb_mac", k: int = 3) -> list:
    """Search OKTIMAS memory for SafeExamBrowser/seb-mac notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safeexambrowser_seb_mac_get_info() -> dict:
    """Return SafeExamBrowser/seb-mac integration info for discovery/registry."""
    return {
        "name": "SafeExamBrowser/seb-mac",
        "repo": "https://github.com/SafeExamBrowser/seb-mac",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAFEEXAMBROWSER_SEB_MAC_AVAILABLE,
        "load_error": _SAFEEXAMBROWSER_SEB_MAC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_safeexambrowser_seb_mac_available",
            "safeexambrowser_seb_mac_memory_add",
            "safeexambrowser_seb_mac_memory_search",
        ],
    }


__all__ = [
    "is_safeexambrowser_seb_mac_available",
    "safeexambrowser_seb_mac_memory_add",
    "safeexambrowser_seb_mac_memory_search",
    "safeexambrowser_seb_mac_get_info",
]

if _SAFEEXAMBROWSER_SEB_MAC_AVAILABLE:
    _logger.info("SafeExamBrowser/seb-mac adapter configured")
else:
    _logger.debug("SafeExamBrowser/seb-mac adapter not configured")
