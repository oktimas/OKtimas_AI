"""jube integration for OKTIMAS.

jube (unverified) [1565] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jube-home/aml-fraud-transaction-monitoring

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JUBE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JUBE_ENDPOINT = _val
        break
_JUBE_AVAILABLE = bool(_JUBE_ENDPOINT)
_JUBE_IMPORT_ERROR = None if _JUBE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jube adapter"
)


_logger = logging.getLogger("oktimas.jube")


def is_jube_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JUBE_AVAILABLE


def jube_memory_add(text: str, namespace: str = "jube") -> str:
    """Store a note in the OKTIMAS memory layer under the jube namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jube_memory_search(query: str, namespace: str = "jube", k: int = 3) -> list:
    """Search OKTIMAS memory for jube notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jube_get_info() -> dict:
    """Return jube integration info for discovery/registry."""
    return {
        "name": "jube",
        "repo": "https://github.com/jube-home/aml-fraud-transaction-monitoring",
        "license": "unverified",
        "kind": "adapter",
        "available": _JUBE_AVAILABLE,
        "load_error": _JUBE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jube_available",
            "jube_memory_add",
            "jube_memory_search",
        ],
    }


__all__ = [
    "is_jube_available",
    "jube_memory_add",
    "jube_memory_search",
    "jube_get_info",
]

if _JUBE_AVAILABLE:
    _logger.info("jube adapter configured")
else:
    _logger.debug("jube adapter not configured")
