"""jq integration for OKTIMAS.

jq (unverified) [475] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jqlang/jq

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JQ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JQ_ENDPOINT = _val
        break
_JQ_AVAILABLE = bool(_JQ_ENDPOINT)
_JQ_IMPORT_ERROR = None if _JQ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jq adapter"
)


_logger = logging.getLogger("oktimas.jq")


def is_jq_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JQ_AVAILABLE


def jq_memory_add(text: str, namespace: str = "jq") -> str:
    """Store a note in the OKTIMAS memory layer under the jq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jq_memory_search(query: str, namespace: str = "jq", k: int = 3) -> list:
    """Search OKTIMAS memory for jq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jq_get_info() -> dict:
    """Return jq integration info for discovery/registry."""
    return {
        "name": "jq",
        "repo": "https://github.com/jqlang/jq",
        "license": "unverified",
        "kind": "adapter",
        "available": _JQ_AVAILABLE,
        "load_error": _JQ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jq_available",
            "jq_memory_add",
            "jq_memory_search",
        ],
    }


__all__ = [
    "is_jq_available",
    "jq_memory_add",
    "jq_memory_search",
    "jq_get_info",
]

if _JQ_AVAILABLE:
    _logger.info("jq adapter configured")
else:
    _logger.debug("jq adapter not configured")
