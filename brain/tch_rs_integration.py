"""Tch-rs integration for OKTIMAS.

Tch-rs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/laurentmazare/tch-rs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TCH_RS_URL',)
_TCH_RS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TCH_RS_ENDPOINT = _val
        break
_TCH_RS_AVAILABLE = bool(_TCH_RS_ENDPOINT)
_TCH_RS_IMPORT_ERROR = None if _TCH_RS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tch-rs adapter"
)


_logger = logging.getLogger("oktimas.tch_rs")


def is_tch_rs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TCH_RS_AVAILABLE


def tch_rs_memory_add(text: str, namespace: str = "tch_rs") -> str:
    """Store a note in the OKTIMAS memory layer under the Tch-rs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tch_rs_memory_search(query: str, namespace: str = "tch_rs", k: int = 3) -> list:
    """Search OKTIMAS memory for Tch-rs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tch_rs_get_info() -> dict:
    """Return Tch-rs integration info for discovery/registry."""
    return {
        "name": "Tch-rs",
        "repo": "https://github.com/laurentmazare/tch-rs",
        "license": "unverified",
        "kind": "adapter",
        "available": _TCH_RS_AVAILABLE,
        "load_error": _TCH_RS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tch_rs_available",
            "tch_rs_memory_add",
            "tch_rs_memory_search",
        ],
    }


__all__ = [
    "is_tch_rs_available",
    "tch_rs_memory_add",
    "tch_rs_memory_search",
    "tch_rs_get_info",
]

if _TCH_RS_AVAILABLE:
    _logger.info("Tch-rs adapter configured")
else:
    _logger.debug("Tch-rs adapter not configured")
