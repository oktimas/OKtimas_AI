"""PyPSA-Eur integration for OKTIMAS.

PyPSA-Eur (unverified) [822] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PyPSA/pypsa-eur

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PYPSA_EUR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYPSA_EUR_ENDPOINT = _val
        break
_PYPSA_EUR_AVAILABLE = bool(_PYPSA_EUR_ENDPOINT)
_PYPSA_EUR_IMPORT_ERROR = None if _PYPSA_EUR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PyPSA-Eur adapter"
)


_logger = logging.getLogger("oktimas.pypsa_eur")


def is_pypsa_eur_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYPSA_EUR_AVAILABLE


def pypsa_eur_memory_add(text: str, namespace: str = "pypsa_eur") -> str:
    """Store a note in the OKTIMAS memory layer under the PyPSA-Eur namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pypsa_eur_memory_search(query: str, namespace: str = "pypsa_eur", k: int = 3) -> list:
    """Search OKTIMAS memory for PyPSA-Eur notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pypsa_eur_get_info() -> dict:
    """Return PyPSA-Eur integration info for discovery/registry."""
    return {
        "name": "PyPSA-Eur",
        "repo": "https://github.com/PyPSA/pypsa-eur",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYPSA_EUR_AVAILABLE,
        "load_error": _PYPSA_EUR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pypsa_eur_available",
            "pypsa_eur_memory_add",
            "pypsa_eur_memory_search",
        ],
    }


__all__ = [
    "is_pypsa_eur_available",
    "pypsa_eur_memory_add",
    "pypsa_eur_memory_search",
    "pypsa_eur_get_info",
]

if _PYPSA_EUR_AVAILABLE:
    _logger.info("PyPSA-Eur adapter configured")
else:
    _logger.debug("PyPSA-Eur adapter not configured")
