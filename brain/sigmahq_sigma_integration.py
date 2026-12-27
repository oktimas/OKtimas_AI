"""SigmaHQ/sigma integration for OKTIMAS.

SigmaHQ/sigma (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sigmahq/sigma

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIGMAHQ_SIGMA_URL',)
_SIGMAHQ_SIGMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIGMAHQ_SIGMA_ENDPOINT = _val
        break
_SIGMAHQ_SIGMA_AVAILABLE = bool(_SIGMAHQ_SIGMA_ENDPOINT)
_SIGMAHQ_SIGMA_IMPORT_ERROR = None if _SIGMAHQ_SIGMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SigmaHQ/sigma adapter"
)


_logger = logging.getLogger("oktimas.sigmahq_sigma")


def is_sigmahq_sigma_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIGMAHQ_SIGMA_AVAILABLE


def sigmahq_sigma_memory_add(text: str, namespace: str = "sigmahq_sigma") -> str:
    """Store a note in the OKTIMAS memory layer under the SigmaHQ/sigma namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sigmahq_sigma_memory_search(query: str, namespace: str = "sigmahq_sigma", k: int = 3) -> list:
    """Search OKTIMAS memory for SigmaHQ/sigma notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sigmahq_sigma_get_info() -> dict:
    """Return SigmaHQ/sigma integration info for discovery/registry."""
    return {
        "name": "SigmaHQ/sigma",
        "repo": "https://github.com/sigmahq/sigma",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIGMAHQ_SIGMA_AVAILABLE,
        "load_error": _SIGMAHQ_SIGMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sigmahq_sigma_available",
            "sigmahq_sigma_memory_add",
            "sigmahq_sigma_memory_search",
        ],
    }


__all__ = [
    "is_sigmahq_sigma_available",
    "sigmahq_sigma_memory_add",
    "sigmahq_sigma_memory_search",
    "sigmahq_sigma_get_info",
]

if _SIGMAHQ_SIGMA_AVAILABLE:
    _logger.info("SigmaHQ/sigma adapter configured")
else:
    _logger.debug("SigmaHQ/sigma adapter not configured")
