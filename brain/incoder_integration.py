"""InCoder integration for OKTIMAS.

InCoder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dpfried/incoder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INCODER_URL',)
_INCODER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INCODER_ENDPOINT = _val
        break
_INCODER_AVAILABLE = bool(_INCODER_ENDPOINT)
_INCODER_IMPORT_ERROR = None if _INCODER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the InCoder adapter"
)


_logger = logging.getLogger("oktimas.incoder")


def is_incoder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INCODER_AVAILABLE


def incoder_memory_add(text: str, namespace: str = "incoder") -> str:
    """Store a note in the OKTIMAS memory layer under the InCoder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def incoder_memory_search(query: str, namespace: str = "incoder", k: int = 3) -> list:
    """Search OKTIMAS memory for InCoder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def incoder_get_info() -> dict:
    """Return InCoder integration info for discovery/registry."""
    return {
        "name": "InCoder",
        "repo": "https://github.com/dpfried/incoder",
        "license": "unverified",
        "kind": "adapter",
        "available": _INCODER_AVAILABLE,
        "load_error": _INCODER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_incoder_available",
            "incoder_memory_add",
            "incoder_memory_search",
        ],
    }


__all__ = [
    "is_incoder_available",
    "incoder_memory_add",
    "incoder_memory_search",
    "incoder_get_info",
]

if _INCODER_AVAILABLE:
    _logger.info("InCoder adapter configured")
else:
    _logger.debug("InCoder adapter not configured")
