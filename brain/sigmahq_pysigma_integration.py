"""SigmaHQ/pySigma integration for OKTIMAS.

SigmaHQ/pySigma (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SigmaHQ/pySigma

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIGMAHQ_PYSIGMA_URL',)
_SIGMAHQ_PYSIGMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIGMAHQ_PYSIGMA_ENDPOINT = _val
        break
_SIGMAHQ_PYSIGMA_AVAILABLE = bool(_SIGMAHQ_PYSIGMA_ENDPOINT)
_SIGMAHQ_PYSIGMA_IMPORT_ERROR = None if _SIGMAHQ_PYSIGMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SigmaHQ/pySigma adapter"
)


_logger = logging.getLogger("oktimas.sigmahq_pysigma")


def is_sigmahq_pysigma_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIGMAHQ_PYSIGMA_AVAILABLE


def sigmahq_pysigma_memory_add(text: str, namespace: str = "sigmahq_pysigma") -> str:
    """Store a note in the OKTIMAS memory layer under the SigmaHQ/pySigma namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sigmahq_pysigma_memory_search(query: str, namespace: str = "sigmahq_pysigma", k: int = 3) -> list:
    """Search OKTIMAS memory for SigmaHQ/pySigma notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sigmahq_pysigma_get_info() -> dict:
    """Return SigmaHQ/pySigma integration info for discovery/registry."""
    return {
        "name": "SigmaHQ/pySigma",
        "repo": "https://github.com/SigmaHQ/pySigma",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIGMAHQ_PYSIGMA_AVAILABLE,
        "load_error": _SIGMAHQ_PYSIGMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sigmahq_pysigma_available",
            "sigmahq_pysigma_memory_add",
            "sigmahq_pysigma_memory_search",
        ],
    }


__all__ = [
    "is_sigmahq_pysigma_available",
    "sigmahq_pysigma_memory_add",
    "sigmahq_pysigma_memory_search",
    "sigmahq_pysigma_get_info",
]

if _SIGMAHQ_PYSIGMA_AVAILABLE:
    _logger.info("SigmaHQ/pySigma adapter configured")
else:
    _logger.debug("SigmaHQ/pySigma adapter not configured")
