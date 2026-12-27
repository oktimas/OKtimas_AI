"""RDT-1B integration for OKTIMAS.

RDT-1B (unverified) [521] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thu-ml/RoboticsDiffusionTransformer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RDT_1B_URL',)
_RDT_1B_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RDT_1B_ENDPOINT = _val
        break
_RDT_1B_AVAILABLE = bool(_RDT_1B_ENDPOINT)
_RDT_1B_IMPORT_ERROR = None if _RDT_1B_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RDT-1B adapter"
)


_logger = logging.getLogger("oktimas.rdt_1b")


def is_rdt_1b_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RDT_1B_AVAILABLE


def rdt_1b_memory_add(text: str, namespace: str = "rdt_1b") -> str:
    """Store a note in the OKTIMAS memory layer under the RDT-1B namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rdt_1b_memory_search(query: str, namespace: str = "rdt_1b", k: int = 3) -> list:
    """Search OKTIMAS memory for RDT-1B notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rdt_1b_get_info() -> dict:
    """Return RDT-1B integration info for discovery/registry."""
    return {
        "name": "RDT-1B",
        "repo": "https://github.com/thu-ml/RoboticsDiffusionTransformer",
        "license": "unverified",
        "kind": "adapter",
        "available": _RDT_1B_AVAILABLE,
        "load_error": _RDT_1B_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rdt_1b_available",
            "rdt_1b_memory_add",
            "rdt_1b_memory_search",
        ],
    }


__all__ = [
    "is_rdt_1b_available",
    "rdt_1b_memory_add",
    "rdt_1b_memory_search",
    "rdt_1b_get_info",
]

if _RDT_1B_AVAILABLE:
    _logger.info("RDT-1B adapter configured")
else:
    _logger.debug("RDT-1B adapter not configured")
