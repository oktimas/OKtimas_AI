"""webpwnized/mutillidae integration for OKTIMAS.

webpwnized/mutillidae (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/webpwnized/mutillidae

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEBPWNIZED_MUTILLIDAE_URL',)
_WEBPWNIZED_MUTILLIDAE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBPWNIZED_MUTILLIDAE_ENDPOINT = _val
        break
_WEBPWNIZED_MUTILLIDAE_AVAILABLE = bool(_WEBPWNIZED_MUTILLIDAE_ENDPOINT)
_WEBPWNIZED_MUTILLIDAE_IMPORT_ERROR = None if _WEBPWNIZED_MUTILLIDAE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the webpwnized/mutillidae adapter"
)


_logger = logging.getLogger("oktimas.webpwnized_mutillidae")


def is_webpwnized_mutillidae_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBPWNIZED_MUTILLIDAE_AVAILABLE


def webpwnized_mutillidae_memory_add(text: str, namespace: str = "webpwnized_mutillidae") -> str:
    """Store a note in the OKTIMAS memory layer under the webpwnized/mutillidae namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webpwnized_mutillidae_memory_search(query: str, namespace: str = "webpwnized_mutillidae", k: int = 3) -> list:
    """Search OKTIMAS memory for webpwnized/mutillidae notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webpwnized_mutillidae_get_info() -> dict:
    """Return webpwnized/mutillidae integration info for discovery/registry."""
    return {
        "name": "webpwnized/mutillidae",
        "repo": "https://github.com/webpwnized/mutillidae",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEBPWNIZED_MUTILLIDAE_AVAILABLE,
        "load_error": _WEBPWNIZED_MUTILLIDAE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webpwnized_mutillidae_available",
            "webpwnized_mutillidae_memory_add",
            "webpwnized_mutillidae_memory_search",
        ],
    }


__all__ = [
    "is_webpwnized_mutillidae_available",
    "webpwnized_mutillidae_memory_add",
    "webpwnized_mutillidae_memory_search",
    "webpwnized_mutillidae_get_info",
]

if _WEBPWNIZED_MUTILLIDAE_AVAILABLE:
    _logger.info("webpwnized/mutillidae adapter configured")
else:
    _logger.debug("webpwnized/mutillidae adapter not configured")
