"""BlueSpiceMediaWiki/BlueSpiceFoundation integration for OKTIMAS.

BlueSpiceMediaWiki/BlueSpiceFoundation (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BlueSpiceMediaWiki/BlueSpiceFoundation

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_URL',)
_BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_ENDPOINT = _val
        break
_BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_AVAILABLE = bool(_BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_ENDPOINT)
_BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_IMPORT_ERROR = None if _BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BlueSpiceMediaWiki/BlueSpiceFoundation adapter"
)


_logger = logging.getLogger("oktimas.bluespicemediawiki_bluespicefoundation")


def is_bluespicemediawiki_bluespicefoundation_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_AVAILABLE


def bluespicemediawiki_bluespicefoundation_memory_add(text: str, namespace: str = "bluespicemediawiki_bluespicefoundation") -> str:
    """Store a note in the OKTIMAS memory layer under the BlueSpiceMediaWiki/BlueSpiceFoundation namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bluespicemediawiki_bluespicefoundation_memory_search(query: str, namespace: str = "bluespicemediawiki_bluespicefoundation", k: int = 3) -> list:
    """Search OKTIMAS memory for BlueSpiceMediaWiki/BlueSpiceFoundation notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bluespicemediawiki_bluespicefoundation_get_info() -> dict:
    """Return BlueSpiceMediaWiki/BlueSpiceFoundation integration info for discovery/registry."""
    return {
        "name": "BlueSpiceMediaWiki/BlueSpiceFoundation",
        "repo": "https://github.com/BlueSpiceMediaWiki/BlueSpiceFoundation",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_AVAILABLE,
        "load_error": _BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bluespicemediawiki_bluespicefoundation_available",
            "bluespicemediawiki_bluespicefoundation_memory_add",
            "bluespicemediawiki_bluespicefoundation_memory_search",
        ],
    }


__all__ = [
    "is_bluespicemediawiki_bluespicefoundation_available",
    "bluespicemediawiki_bluespicefoundation_memory_add",
    "bluespicemediawiki_bluespicefoundation_memory_search",
    "bluespicemediawiki_bluespicefoundation_get_info",
]

if _BLUESPICEMEDIAWIKI_BLUESPICEFOUNDATION_AVAILABLE:
    _logger.info("BlueSpiceMediaWiki/BlueSpiceFoundation adapter configured")
else:
    _logger.debug("BlueSpiceMediaWiki/BlueSpiceFoundation adapter not configured")
