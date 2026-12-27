"""Estuary Flow integration for OKTIMAS.

Estuary Flow (unverified) [444] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/estuary/flow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ESTUARY_FLOW_URL',)
_ESTUARY_FLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ESTUARY_FLOW_ENDPOINT = _val
        break
_ESTUARY_FLOW_AVAILABLE = bool(_ESTUARY_FLOW_ENDPOINT)
_ESTUARY_FLOW_IMPORT_ERROR = None if _ESTUARY_FLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Estuary Flow adapter"
)


_logger = logging.getLogger("oktimas.estuary_flow")


def is_estuary_flow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ESTUARY_FLOW_AVAILABLE


def estuary_flow_memory_add(text: str, namespace: str = "estuary_flow") -> str:
    """Store a note in the OKTIMAS memory layer under the Estuary Flow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def estuary_flow_memory_search(query: str, namespace: str = "estuary_flow", k: int = 3) -> list:
    """Search OKTIMAS memory for Estuary Flow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def estuary_flow_get_info() -> dict:
    """Return Estuary Flow integration info for discovery/registry."""
    return {
        "name": "Estuary Flow",
        "repo": "https://github.com/estuary/flow",
        "license": "unverified",
        "kind": "adapter",
        "available": _ESTUARY_FLOW_AVAILABLE,
        "load_error": _ESTUARY_FLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_estuary_flow_available",
            "estuary_flow_memory_add",
            "estuary_flow_memory_search",
        ],
    }


__all__ = [
    "is_estuary_flow_available",
    "estuary_flow_memory_add",
    "estuary_flow_memory_search",
    "estuary_flow_get_info",
]

if _ESTUARY_FLOW_AVAILABLE:
    _logger.info("Estuary Flow adapter configured")
else:
    _logger.debug("Estuary Flow adapter not configured")
