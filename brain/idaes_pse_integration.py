"""IDAES/idaes-pse integration for OKTIMAS.

IDAES/idaes-pse (unverified) [1258] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/IDAES/idaes-pse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_IDAES_PSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IDAES_PSE_ENDPOINT = _val
        break
_IDAES_PSE_AVAILABLE = bool(_IDAES_PSE_ENDPOINT)
_IDAES_PSE_IMPORT_ERROR = None if _IDAES_PSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the IDAES/idaes-pse adapter"
)


_logger = logging.getLogger("oktimas.idaes_pse")


def is_idaes_pse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IDAES_PSE_AVAILABLE


def idaes_pse_memory_add(text: str, namespace: str = "idaes_pse") -> str:
    """Store a note in the OKTIMAS memory layer under the IDAES/idaes-pse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def idaes_pse_memory_search(query: str, namespace: str = "idaes_pse", k: int = 3) -> list:
    """Search OKTIMAS memory for IDAES/idaes-pse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def idaes_pse_get_info() -> dict:
    """Return IDAES/idaes-pse integration info for discovery/registry."""
    return {
        "name": "IDAES/idaes-pse",
        "repo": "https://github.com/IDAES/idaes-pse",
        "license": "unverified",
        "kind": "adapter",
        "available": _IDAES_PSE_AVAILABLE,
        "load_error": _IDAES_PSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_idaes_pse_available",
            "idaes_pse_memory_add",
            "idaes_pse_memory_search",
        ],
    }


__all__ = [
    "is_idaes_pse_available",
    "idaes_pse_memory_add",
    "idaes_pse_memory_search",
    "idaes_pse_get_info",
]

if _IDAES_PSE_AVAILABLE:
    _logger.info("IDAES/idaes-pse adapter configured")
else:
    _logger.debug("IDAES/idaes-pse adapter not configured")
