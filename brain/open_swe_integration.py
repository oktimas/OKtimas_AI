"""Open SWE integration for OKTIMAS.

Open SWE (unverified) [333] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/open-swe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_SWE_URL',)
_OPEN_SWE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SWE_ENDPOINT = _val
        break
_OPEN_SWE_AVAILABLE = bool(_OPEN_SWE_ENDPOINT)
_OPEN_SWE_IMPORT_ERROR = None if _OPEN_SWE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open SWE adapter"
)


_logger = logging.getLogger("oktimas.open_swe")


def is_open_swe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SWE_AVAILABLE


def open_swe_memory_add(text: str, namespace: str = "open_swe") -> str:
    """Store a note in the OKTIMAS memory layer under the Open SWE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_swe_memory_search(query: str, namespace: str = "open_swe", k: int = 3) -> list:
    """Search OKTIMAS memory for Open SWE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_swe_get_info() -> dict:
    """Return Open SWE integration info for discovery/registry."""
    return {
        "name": "Open SWE",
        "repo": "https://github.com/langchain-ai/open-swe",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_SWE_AVAILABLE,
        "load_error": _OPEN_SWE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_swe_available",
            "open_swe_memory_add",
            "open_swe_memory_search",
        ],
    }


__all__ = [
    "is_open_swe_available",
    "open_swe_memory_add",
    "open_swe_memory_search",
    "open_swe_get_info",
]

if _OPEN_SWE_AVAILABLE:
    _logger.info("Open SWE adapter configured")
else:
    _logger.debug("Open SWE adapter not configured")
