"""ActivityWatch/docs integration for OKTIMAS.

ActivityWatch/docs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ActivityWatch/docs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACTIVITYWATCH_DOCS_URL',)
_ACTIVITYWATCH_DOCS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACTIVITYWATCH_DOCS_ENDPOINT = _val
        break
_ACTIVITYWATCH_DOCS_AVAILABLE = bool(_ACTIVITYWATCH_DOCS_ENDPOINT)
_ACTIVITYWATCH_DOCS_IMPORT_ERROR = None if _ACTIVITYWATCH_DOCS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ActivityWatch/docs adapter"
)


_logger = logging.getLogger("oktimas.activitywatch_docs")


def is_activitywatch_docs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACTIVITYWATCH_DOCS_AVAILABLE


def activitywatch_docs_memory_add(text: str, namespace: str = "activitywatch_docs") -> str:
    """Store a note in the OKTIMAS memory layer under the ActivityWatch/docs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def activitywatch_docs_memory_search(query: str, namespace: str = "activitywatch_docs", k: int = 3) -> list:
    """Search OKTIMAS memory for ActivityWatch/docs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def activitywatch_docs_get_info() -> dict:
    """Return ActivityWatch/docs integration info for discovery/registry."""
    return {
        "name": "ActivityWatch/docs",
        "repo": "https://github.com/ActivityWatch/docs",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACTIVITYWATCH_DOCS_AVAILABLE,
        "load_error": _ACTIVITYWATCH_DOCS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_activitywatch_docs_available",
            "activitywatch_docs_memory_add",
            "activitywatch_docs_memory_search",
        ],
    }


__all__ = [
    "is_activitywatch_docs_available",
    "activitywatch_docs_memory_add",
    "activitywatch_docs_memory_search",
    "activitywatch_docs_get_info",
]

if _ACTIVITYWATCH_DOCS_AVAILABLE:
    _logger.info("ActivityWatch/docs adapter configured")
else:
    _logger.debug("ActivityWatch/docs adapter not configured")
