"""gumyr/cq_warehouse integration for OKTIMAS.

gumyr/cq_warehouse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gumyr/cq_warehouse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GUMYR_CQ_WAREHOUSE_URL',)
_GUMYR_CQ_WAREHOUSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GUMYR_CQ_WAREHOUSE_ENDPOINT = _val
        break
_GUMYR_CQ_WAREHOUSE_AVAILABLE = bool(_GUMYR_CQ_WAREHOUSE_ENDPOINT)
_GUMYR_CQ_WAREHOUSE_IMPORT_ERROR = None if _GUMYR_CQ_WAREHOUSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gumyr/cq_warehouse adapter"
)


_logger = logging.getLogger("oktimas.gumyr_cq_warehouse")


def is_gumyr_cq_warehouse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GUMYR_CQ_WAREHOUSE_AVAILABLE


def gumyr_cq_warehouse_memory_add(text: str, namespace: str = "gumyr_cq_warehouse") -> str:
    """Store a note in the OKTIMAS memory layer under the gumyr/cq_warehouse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gumyr_cq_warehouse_memory_search(query: str, namespace: str = "gumyr_cq_warehouse", k: int = 3) -> list:
    """Search OKTIMAS memory for gumyr/cq_warehouse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gumyr_cq_warehouse_get_info() -> dict:
    """Return gumyr/cq_warehouse integration info for discovery/registry."""
    return {
        "name": "gumyr/cq_warehouse",
        "repo": "https://github.com/gumyr/cq_warehouse",
        "license": "unverified",
        "kind": "adapter",
        "available": _GUMYR_CQ_WAREHOUSE_AVAILABLE,
        "load_error": _GUMYR_CQ_WAREHOUSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gumyr_cq_warehouse_available",
            "gumyr_cq_warehouse_memory_add",
            "gumyr_cq_warehouse_memory_search",
        ],
    }


__all__ = [
    "is_gumyr_cq_warehouse_available",
    "gumyr_cq_warehouse_memory_add",
    "gumyr_cq_warehouse_memory_search",
    "gumyr_cq_warehouse_get_info",
]

if _GUMYR_CQ_WAREHOUSE_AVAILABLE:
    _logger.info("gumyr/cq_warehouse adapter configured")
else:
    _logger.debug("gumyr/cq_warehouse adapter not configured")
