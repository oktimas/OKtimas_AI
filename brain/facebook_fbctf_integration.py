"""facebook/fbctf integration for OKTIMAS.

facebook/fbctf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebook/fbctf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FACEBOOK_FBCTF_URL',)
_FACEBOOK_FBCTF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FACEBOOK_FBCTF_ENDPOINT = _val
        break
_FACEBOOK_FBCTF_AVAILABLE = bool(_FACEBOOK_FBCTF_ENDPOINT)
_FACEBOOK_FBCTF_IMPORT_ERROR = None if _FACEBOOK_FBCTF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the facebook/fbctf adapter"
)


_logger = logging.getLogger("oktimas.facebook_fbctf")


def is_facebook_fbctf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FACEBOOK_FBCTF_AVAILABLE


def facebook_fbctf_memory_add(text: str, namespace: str = "facebook_fbctf") -> str:
    """Store a note in the OKTIMAS memory layer under the facebook/fbctf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def facebook_fbctf_memory_search(query: str, namespace: str = "facebook_fbctf", k: int = 3) -> list:
    """Search OKTIMAS memory for facebook/fbctf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def facebook_fbctf_get_info() -> dict:
    """Return facebook/fbctf integration info for discovery/registry."""
    return {
        "name": "facebook/fbctf",
        "repo": "https://github.com/facebook/fbctf",
        "license": "unverified",
        "kind": "adapter",
        "available": _FACEBOOK_FBCTF_AVAILABLE,
        "load_error": _FACEBOOK_FBCTF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_facebook_fbctf_available",
            "facebook_fbctf_memory_add",
            "facebook_fbctf_memory_search",
        ],
    }


__all__ = [
    "is_facebook_fbctf_available",
    "facebook_fbctf_memory_add",
    "facebook_fbctf_memory_search",
    "facebook_fbctf_get_info",
]

if _FACEBOOK_FBCTF_AVAILABLE:
    _logger.info("facebook/fbctf adapter configured")
else:
    _logger.debug("facebook/fbctf adapter not configured")
