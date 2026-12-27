"""PMEAL/OpenPNM integration for OKTIMAS.

PMEAL/OpenPNM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PMEAL/OpenPNM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PMEAL_OPENPNM_URL',)
_PMEAL_OPENPNM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PMEAL_OPENPNM_ENDPOINT = _val
        break
_PMEAL_OPENPNM_AVAILABLE = bool(_PMEAL_OPENPNM_ENDPOINT)
_PMEAL_OPENPNM_IMPORT_ERROR = None if _PMEAL_OPENPNM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PMEAL/OpenPNM adapter"
)


_logger = logging.getLogger("oktimas.pmeal_openpnm")


def is_pmeal_openpnm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PMEAL_OPENPNM_AVAILABLE


def pmeal_openpnm_memory_add(text: str, namespace: str = "pmeal_openpnm") -> str:
    """Store a note in the OKTIMAS memory layer under the PMEAL/OpenPNM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pmeal_openpnm_memory_search(query: str, namespace: str = "pmeal_openpnm", k: int = 3) -> list:
    """Search OKTIMAS memory for PMEAL/OpenPNM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pmeal_openpnm_get_info() -> dict:
    """Return PMEAL/OpenPNM integration info for discovery/registry."""
    return {
        "name": "PMEAL/OpenPNM",
        "repo": "https://github.com/PMEAL/OpenPNM",
        "license": "unverified",
        "kind": "adapter",
        "available": _PMEAL_OPENPNM_AVAILABLE,
        "load_error": _PMEAL_OPENPNM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pmeal_openpnm_available",
            "pmeal_openpnm_memory_add",
            "pmeal_openpnm_memory_search",
        ],
    }


__all__ = [
    "is_pmeal_openpnm_available",
    "pmeal_openpnm_memory_add",
    "pmeal_openpnm_memory_search",
    "pmeal_openpnm_get_info",
]

if _PMEAL_OPENPNM_AVAILABLE:
    _logger.info("PMEAL/OpenPNM adapter configured")
else:
    _logger.debug("PMEAL/OpenPNM adapter not configured")
