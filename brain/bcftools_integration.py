"""bcftools integration for OKTIMAS.

bcftools (unverified) [1011] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samtools/bcftools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BCFTOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BCFTOOLS_ENDPOINT = _val
        break
_BCFTOOLS_AVAILABLE = bool(_BCFTOOLS_ENDPOINT)
_BCFTOOLS_IMPORT_ERROR = None if _BCFTOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bcftools adapter"
)


_logger = logging.getLogger("oktimas.bcftools")


def is_bcftools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BCFTOOLS_AVAILABLE


def bcftools_memory_add(text: str, namespace: str = "bcftools") -> str:
    """Store a note in the OKTIMAS memory layer under the bcftools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bcftools_memory_search(query: str, namespace: str = "bcftools", k: int = 3) -> list:
    """Search OKTIMAS memory for bcftools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bcftools_get_info() -> dict:
    """Return bcftools integration info for discovery/registry."""
    return {
        "name": "bcftools",
        "repo": "https://github.com/samtools/bcftools",
        "license": "unverified",
        "kind": "adapter",
        "available": _BCFTOOLS_AVAILABLE,
        "load_error": _BCFTOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bcftools_available",
            "bcftools_memory_add",
            "bcftools_memory_search",
        ],
    }


__all__ = [
    "is_bcftools_available",
    "bcftools_memory_add",
    "bcftools_memory_search",
    "bcftools_get_info",
]

if _BCFTOOLS_AVAILABLE:
    _logger.info("bcftools adapter configured")
else:
    _logger.debug("bcftools adapter not configured")
