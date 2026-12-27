"""SciCode integration for OKTIMAS.

SciCode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scicode-bench/scicode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCICODE_URL',)
_SCICODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCICODE_ENDPOINT = _val
        break
_SCICODE_AVAILABLE = bool(_SCICODE_ENDPOINT)
_SCICODE_IMPORT_ERROR = None if _SCICODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SciCode adapter"
)


_logger = logging.getLogger("oktimas.scicode")


def is_scicode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCICODE_AVAILABLE


def scicode_memory_add(text: str, namespace: str = "scicode") -> str:
    """Store a note in the OKTIMAS memory layer under the SciCode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scicode_memory_search(query: str, namespace: str = "scicode", k: int = 3) -> list:
    """Search OKTIMAS memory for SciCode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scicode_get_info() -> dict:
    """Return SciCode integration info for discovery/registry."""
    return {
        "name": "SciCode",
        "repo": "https://github.com/scicode-bench/scicode",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCICODE_AVAILABLE,
        "load_error": _SCICODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scicode_available",
            "scicode_memory_add",
            "scicode_memory_search",
        ],
    }


__all__ = [
    "is_scicode_available",
    "scicode_memory_add",
    "scicode_memory_search",
    "scicode_get_info",
]

if _SCICODE_AVAILABLE:
    _logger.info("SciCode adapter configured")
else:
    _logger.debug("SciCode adapter not configured")
