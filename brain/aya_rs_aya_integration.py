"""aya-rs/aya integration for OKTIMAS.

aya-rs/aya (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aya-rs/aya

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AYA_RS_AYA_URL',)
_AYA_RS_AYA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AYA_RS_AYA_ENDPOINT = _val
        break
_AYA_RS_AYA_AVAILABLE = bool(_AYA_RS_AYA_ENDPOINT)
_AYA_RS_AYA_IMPORT_ERROR = None if _AYA_RS_AYA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the aya-rs/aya adapter"
)


_logger = logging.getLogger("oktimas.aya_rs_aya")


def is_aya_rs_aya_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AYA_RS_AYA_AVAILABLE


def aya_rs_aya_memory_add(text: str, namespace: str = "aya_rs_aya") -> str:
    """Store a note in the OKTIMAS memory layer under the aya-rs/aya namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aya_rs_aya_memory_search(query: str, namespace: str = "aya_rs_aya", k: int = 3) -> list:
    """Search OKTIMAS memory for aya-rs/aya notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aya_rs_aya_get_info() -> dict:
    """Return aya-rs/aya integration info for discovery/registry."""
    return {
        "name": "aya-rs/aya",
        "repo": "https://github.com/aya-rs/aya",
        "license": "unverified",
        "kind": "adapter",
        "available": _AYA_RS_AYA_AVAILABLE,
        "load_error": _AYA_RS_AYA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aya_rs_aya_available",
            "aya_rs_aya_memory_add",
            "aya_rs_aya_memory_search",
        ],
    }


__all__ = [
    "is_aya_rs_aya_available",
    "aya_rs_aya_memory_add",
    "aya_rs_aya_memory_search",
    "aya_rs_aya_get_info",
]

if _AYA_RS_AYA_AVAILABLE:
    _logger.info("aya-rs/aya adapter configured")
else:
    _logger.debug("aya-rs/aya adapter not configured")
