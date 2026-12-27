"""bonsai-rx/bonsai integration for OKTIMAS.

bonsai-rx/bonsai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bonsai-rx/bonsai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BONSAI_RX_BONSAI_URL',)
_BONSAI_RX_BONSAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BONSAI_RX_BONSAI_ENDPOINT = _val
        break
_BONSAI_RX_BONSAI_AVAILABLE = bool(_BONSAI_RX_BONSAI_ENDPOINT)
_BONSAI_RX_BONSAI_IMPORT_ERROR = None if _BONSAI_RX_BONSAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bonsai-rx/bonsai adapter"
)


_logger = logging.getLogger("oktimas.bonsai_rx_bonsai")


def is_bonsai_rx_bonsai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BONSAI_RX_BONSAI_AVAILABLE


def bonsai_rx_bonsai_memory_add(text: str, namespace: str = "bonsai_rx_bonsai") -> str:
    """Store a note in the OKTIMAS memory layer under the bonsai-rx/bonsai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bonsai_rx_bonsai_memory_search(query: str, namespace: str = "bonsai_rx_bonsai", k: int = 3) -> list:
    """Search OKTIMAS memory for bonsai-rx/bonsai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bonsai_rx_bonsai_get_info() -> dict:
    """Return bonsai-rx/bonsai integration info for discovery/registry."""
    return {
        "name": "bonsai-rx/bonsai",
        "repo": "https://github.com/bonsai-rx/bonsai",
        "license": "unverified",
        "kind": "adapter",
        "available": _BONSAI_RX_BONSAI_AVAILABLE,
        "load_error": _BONSAI_RX_BONSAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bonsai_rx_bonsai_available",
            "bonsai_rx_bonsai_memory_add",
            "bonsai_rx_bonsai_memory_search",
        ],
    }


__all__ = [
    "is_bonsai_rx_bonsai_available",
    "bonsai_rx_bonsai_memory_add",
    "bonsai_rx_bonsai_memory_search",
    "bonsai_rx_bonsai_get_info",
]

if _BONSAI_RX_BONSAI_AVAILABLE:
    _logger.info("bonsai-rx/bonsai adapter configured")
else:
    _logger.debug("bonsai-rx/bonsai adapter not configured")
