"""openbao integration for OKTIMAS.

openbao (unverified) [1469] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openbao/openbao

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENBAO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBAO_ENDPOINT = _val
        break
_OPENBAO_AVAILABLE = bool(_OPENBAO_ENDPOINT)
_OPENBAO_IMPORT_ERROR = None if _OPENBAO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openbao adapter"
)


_logger = logging.getLogger("oktimas.openbao")


def is_openbao_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBAO_AVAILABLE


def openbao_memory_add(text: str, namespace: str = "openbao") -> str:
    """Store a note in the OKTIMAS memory layer under the openbao namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbao_memory_search(query: str, namespace: str = "openbao", k: int = 3) -> list:
    """Search OKTIMAS memory for openbao notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbao_get_info() -> dict:
    """Return openbao integration info for discovery/registry."""
    return {
        "name": "openbao",
        "repo": "https://github.com/openbao/openbao",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBAO_AVAILABLE,
        "load_error": _OPENBAO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openbao_available",
            "openbao_memory_add",
            "openbao_memory_search",
        ],
    }


__all__ = [
    "is_openbao_available",
    "openbao_memory_add",
    "openbao_memory_search",
    "openbao_get_info",
]

if _OPENBAO_AVAILABLE:
    _logger.info("openbao adapter configured")
else:
    _logger.debug("openbao adapter not configured")
