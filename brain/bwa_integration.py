"""BWA integration for OKTIMAS.

BWA (unverified) [1012] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lh3/bwa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BWA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BWA_ENDPOINT = _val
        break
_BWA_AVAILABLE = bool(_BWA_ENDPOINT)
_BWA_IMPORT_ERROR = None if _BWA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BWA adapter"
)


_logger = logging.getLogger("oktimas.bwa")


def is_bwa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BWA_AVAILABLE


def bwa_memory_add(text: str, namespace: str = "bwa") -> str:
    """Store a note in the OKTIMAS memory layer under the BWA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bwa_memory_search(query: str, namespace: str = "bwa", k: int = 3) -> list:
    """Search OKTIMAS memory for BWA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bwa_get_info() -> dict:
    """Return BWA integration info for discovery/registry."""
    return {
        "name": "BWA",
        "repo": "https://github.com/lh3/bwa",
        "license": "unverified",
        "kind": "adapter",
        "available": _BWA_AVAILABLE,
        "load_error": _BWA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bwa_available",
            "bwa_memory_add",
            "bwa_memory_search",
        ],
    }


__all__ = [
    "is_bwa_available",
    "bwa_memory_add",
    "bwa_memory_search",
    "bwa_get_info",
]

if _BWA_AVAILABLE:
    _logger.info("BWA adapter configured")
else:
    _logger.debug("BWA adapter not configured")
