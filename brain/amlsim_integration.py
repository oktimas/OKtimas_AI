"""AMLSim integration for OKTIMAS.

AMLSim (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ibm/amlsim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMLSIM_URL',)
_AMLSIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMLSIM_ENDPOINT = _val
        break
_AMLSIM_AVAILABLE = bool(_AMLSIM_ENDPOINT)
_AMLSIM_IMPORT_ERROR = None if _AMLSIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AMLSim adapter"
)


_logger = logging.getLogger("oktimas.amlsim")


def is_amlsim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMLSIM_AVAILABLE


def amlsim_memory_add(text: str, namespace: str = "amlsim") -> str:
    """Store a note in the OKTIMAS memory layer under the AMLSim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amlsim_memory_search(query: str, namespace: str = "amlsim", k: int = 3) -> list:
    """Search OKTIMAS memory for AMLSim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amlsim_get_info() -> dict:
    """Return AMLSim integration info for discovery/registry."""
    return {
        "name": "AMLSim",
        "repo": "https://github.com/ibm/amlsim",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMLSIM_AVAILABLE,
        "load_error": _AMLSIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amlsim_available",
            "amlsim_memory_add",
            "amlsim_memory_search",
        ],
    }


__all__ = [
    "is_amlsim_available",
    "amlsim_memory_add",
    "amlsim_memory_search",
    "amlsim_get_info",
]

if _AMLSIM_AVAILABLE:
    _logger.info("AMLSim adapter configured")
else:
    _logger.debug("AMLSim adapter not configured")
