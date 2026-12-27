"""samtools integration for OKTIMAS.

samtools (unverified) [1010] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samtools/samtools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SAMTOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAMTOOLS_ENDPOINT = _val
        break
_SAMTOOLS_AVAILABLE = bool(_SAMTOOLS_ENDPOINT)
_SAMTOOLS_IMPORT_ERROR = None if _SAMTOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the samtools adapter"
)


_logger = logging.getLogger("oktimas.samtools")


def is_samtools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAMTOOLS_AVAILABLE


def samtools_memory_add(text: str, namespace: str = "samtools") -> str:
    """Store a note in the OKTIMAS memory layer under the samtools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def samtools_memory_search(query: str, namespace: str = "samtools", k: int = 3) -> list:
    """Search OKTIMAS memory for samtools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def samtools_get_info() -> dict:
    """Return samtools integration info for discovery/registry."""
    return {
        "name": "samtools",
        "repo": "https://github.com/samtools/samtools",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAMTOOLS_AVAILABLE,
        "load_error": _SAMTOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_samtools_available",
            "samtools_memory_add",
            "samtools_memory_search",
        ],
    }


__all__ = [
    "is_samtools_available",
    "samtools_memory_add",
    "samtools_memory_search",
    "samtools_get_info",
]

if _SAMTOOLS_AVAILABLE:
    _logger.info("samtools adapter configured")
else:
    _logger.debug("samtools adapter not configured")
