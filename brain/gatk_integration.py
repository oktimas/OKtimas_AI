"""GATK integration for OKTIMAS.

GATK (unverified) [1009] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/broadinstitute/gatk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GATK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GATK_ENDPOINT = _val
        break
_GATK_AVAILABLE = bool(_GATK_ENDPOINT)
_GATK_IMPORT_ERROR = None if _GATK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GATK adapter"
)


_logger = logging.getLogger("oktimas.gatk")


def is_gatk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GATK_AVAILABLE


def gatk_memory_add(text: str, namespace: str = "gatk") -> str:
    """Store a note in the OKTIMAS memory layer under the GATK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gatk_memory_search(query: str, namespace: str = "gatk", k: int = 3) -> list:
    """Search OKTIMAS memory for GATK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gatk_get_info() -> dict:
    """Return GATK integration info for discovery/registry."""
    return {
        "name": "GATK",
        "repo": "https://github.com/broadinstitute/gatk",
        "license": "unverified",
        "kind": "adapter",
        "available": _GATK_AVAILABLE,
        "load_error": _GATK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gatk_available",
            "gatk_memory_add",
            "gatk_memory_search",
        ],
    }


__all__ = [
    "is_gatk_available",
    "gatk_memory_add",
    "gatk_memory_search",
    "gatk_get_info",
]

if _GATK_AVAILABLE:
    _logger.info("GATK adapter configured")
else:
    _logger.debug("GATK adapter not configured")
