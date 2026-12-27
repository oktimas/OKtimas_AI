"""scikit-hep/iminuit integration for OKTIMAS.

scikit-hep/iminuit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scikit-hep/iminuit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCIKIT_HEP_IMINUIT_URL',)
_SCIKIT_HEP_IMINUIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCIKIT_HEP_IMINUIT_ENDPOINT = _val
        break
_SCIKIT_HEP_IMINUIT_AVAILABLE = bool(_SCIKIT_HEP_IMINUIT_ENDPOINT)
_SCIKIT_HEP_IMINUIT_IMPORT_ERROR = None if _SCIKIT_HEP_IMINUIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scikit-hep/iminuit adapter"
)


_logger = logging.getLogger("oktimas.scikit_hep_iminuit")


def is_scikit_hep_iminuit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCIKIT_HEP_IMINUIT_AVAILABLE


def scikit_hep_iminuit_memory_add(text: str, namespace: str = "scikit_hep_iminuit") -> str:
    """Store a note in the OKTIMAS memory layer under the scikit-hep/iminuit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scikit_hep_iminuit_memory_search(query: str, namespace: str = "scikit_hep_iminuit", k: int = 3) -> list:
    """Search OKTIMAS memory for scikit-hep/iminuit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scikit_hep_iminuit_get_info() -> dict:
    """Return scikit-hep/iminuit integration info for discovery/registry."""
    return {
        "name": "scikit-hep/iminuit",
        "repo": "https://github.com/scikit-hep/iminuit",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCIKIT_HEP_IMINUIT_AVAILABLE,
        "load_error": _SCIKIT_HEP_IMINUIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scikit_hep_iminuit_available",
            "scikit_hep_iminuit_memory_add",
            "scikit_hep_iminuit_memory_search",
        ],
    }


__all__ = [
    "is_scikit_hep_iminuit_available",
    "scikit_hep_iminuit_memory_add",
    "scikit_hep_iminuit_memory_search",
    "scikit_hep_iminuit_get_info",
]

if _SCIKIT_HEP_IMINUIT_AVAILABLE:
    _logger.info("scikit-hep/iminuit adapter configured")
else:
    _logger.debug("scikit-hep/iminuit adapter not configured")
