"""complianceascode integration for OKTIMAS.

complianceascode (unverified) [1581] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ComplianceAsCode/content

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CONTENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONTENT_ENDPOINT = _val
        break
_CONTENT_AVAILABLE = bool(_CONTENT_ENDPOINT)
_CONTENT_IMPORT_ERROR = None if _CONTENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the complianceascode adapter"
)


_logger = logging.getLogger("oktimas.content")


def is_content_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONTENT_AVAILABLE


def content_memory_add(text: str, namespace: str = "content") -> str:
    """Store a note in the OKTIMAS memory layer under the complianceascode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def content_memory_search(query: str, namespace: str = "content", k: int = 3) -> list:
    """Search OKTIMAS memory for complianceascode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def content_get_info() -> dict:
    """Return complianceascode integration info for discovery/registry."""
    return {
        "name": "complianceascode",
        "repo": "https://github.com/ComplianceAsCode/content",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONTENT_AVAILABLE,
        "load_error": _CONTENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_content_available",
            "content_memory_add",
            "content_memory_search",
        ],
    }


__all__ = [
    "is_content_available",
    "content_memory_add",
    "content_memory_search",
    "content_get_info",
]

if _CONTENT_AVAILABLE:
    _logger.info("complianceascode adapter configured")
else:
    _logger.debug("complianceascode adapter not configured")
