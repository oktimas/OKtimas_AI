"""eg4000/SKU110K_CVPR19 integration for OKTIMAS.

eg4000/SKU110K_CVPR19 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eg4000/SKU110K_CVPR19

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EG4000_SKU110K_CVPR19_URL',)
_EG4000_SKU110K_CVPR19_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EG4000_SKU110K_CVPR19_ENDPOINT = _val
        break
_EG4000_SKU110K_CVPR19_AVAILABLE = bool(_EG4000_SKU110K_CVPR19_ENDPOINT)
_EG4000_SKU110K_CVPR19_IMPORT_ERROR = None if _EG4000_SKU110K_CVPR19_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eg4000/SKU110K_CVPR19 adapter"
)


_logger = logging.getLogger("oktimas.eg4000_sku110k_cvpr19")


def is_eg4000_sku110k_cvpr19_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EG4000_SKU110K_CVPR19_AVAILABLE


def eg4000_sku110k_cvpr19_memory_add(text: str, namespace: str = "eg4000_sku110k_cvpr19") -> str:
    """Store a note in the OKTIMAS memory layer under the eg4000/SKU110K_CVPR19 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eg4000_sku110k_cvpr19_memory_search(query: str, namespace: str = "eg4000_sku110k_cvpr19", k: int = 3) -> list:
    """Search OKTIMAS memory for eg4000/SKU110K_CVPR19 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eg4000_sku110k_cvpr19_get_info() -> dict:
    """Return eg4000/SKU110K_CVPR19 integration info for discovery/registry."""
    return {
        "name": "eg4000/SKU110K_CVPR19",
        "repo": "https://github.com/eg4000/SKU110K_CVPR19",
        "license": "unverified",
        "kind": "adapter",
        "available": _EG4000_SKU110K_CVPR19_AVAILABLE,
        "load_error": _EG4000_SKU110K_CVPR19_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eg4000_sku110k_cvpr19_available",
            "eg4000_sku110k_cvpr19_memory_add",
            "eg4000_sku110k_cvpr19_memory_search",
        ],
    }


__all__ = [
    "is_eg4000_sku110k_cvpr19_available",
    "eg4000_sku110k_cvpr19_memory_add",
    "eg4000_sku110k_cvpr19_memory_search",
    "eg4000_sku110k_cvpr19_get_info",
]

if _EG4000_SKU110K_CVPR19_AVAILABLE:
    _logger.info("eg4000/SKU110K_CVPR19 adapter configured")
else:
    _logger.debug("eg4000/SKU110K_CVPR19 adapter not configured")
