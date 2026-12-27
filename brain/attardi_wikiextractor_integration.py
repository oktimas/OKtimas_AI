"""attardi/wikiextractor integration for OKTIMAS.

attardi/wikiextractor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/attardi/wikiextractor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATTARDI_WIKIEXTRACTOR_URL',)
_ATTARDI_WIKIEXTRACTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATTARDI_WIKIEXTRACTOR_ENDPOINT = _val
        break
_ATTARDI_WIKIEXTRACTOR_AVAILABLE = bool(_ATTARDI_WIKIEXTRACTOR_ENDPOINT)
_ATTARDI_WIKIEXTRACTOR_IMPORT_ERROR = None if _ATTARDI_WIKIEXTRACTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the attardi/wikiextractor adapter"
)


_logger = logging.getLogger("oktimas.attardi_wikiextractor")


def is_attardi_wikiextractor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATTARDI_WIKIEXTRACTOR_AVAILABLE


def attardi_wikiextractor_memory_add(text: str, namespace: str = "attardi_wikiextractor") -> str:
    """Store a note in the OKTIMAS memory layer under the attardi/wikiextractor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def attardi_wikiextractor_memory_search(query: str, namespace: str = "attardi_wikiextractor", k: int = 3) -> list:
    """Search OKTIMAS memory for attardi/wikiextractor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def attardi_wikiextractor_get_info() -> dict:
    """Return attardi/wikiextractor integration info for discovery/registry."""
    return {
        "name": "attardi/wikiextractor",
        "repo": "https://github.com/attardi/wikiextractor",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATTARDI_WIKIEXTRACTOR_AVAILABLE,
        "load_error": _ATTARDI_WIKIEXTRACTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_attardi_wikiextractor_available",
            "attardi_wikiextractor_memory_add",
            "attardi_wikiextractor_memory_search",
        ],
    }


__all__ = [
    "is_attardi_wikiextractor_available",
    "attardi_wikiextractor_memory_add",
    "attardi_wikiextractor_memory_search",
    "attardi_wikiextractor_get_info",
]

if _ATTARDI_WIKIEXTRACTOR_AVAILABLE:
    _logger.info("attardi/wikiextractor adapter configured")
else:
    _logger.debug("attardi/wikiextractor adapter not configured")
