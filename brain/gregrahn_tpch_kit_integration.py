"""gregrahn/tpch-kit integration for OKTIMAS.

gregrahn/tpch-kit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gregrahn/tpch-kit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GREGRAHN_TPCH_KIT_URL',)
_GREGRAHN_TPCH_KIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GREGRAHN_TPCH_KIT_ENDPOINT = _val
        break
_GREGRAHN_TPCH_KIT_AVAILABLE = bool(_GREGRAHN_TPCH_KIT_ENDPOINT)
_GREGRAHN_TPCH_KIT_IMPORT_ERROR = None if _GREGRAHN_TPCH_KIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gregrahn/tpch-kit adapter"
)


_logger = logging.getLogger("oktimas.gregrahn_tpch_kit")


def is_gregrahn_tpch_kit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GREGRAHN_TPCH_KIT_AVAILABLE


def gregrahn_tpch_kit_memory_add(text: str, namespace: str = "gregrahn_tpch_kit") -> str:
    """Store a note in the OKTIMAS memory layer under the gregrahn/tpch-kit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gregrahn_tpch_kit_memory_search(query: str, namespace: str = "gregrahn_tpch_kit", k: int = 3) -> list:
    """Search OKTIMAS memory for gregrahn/tpch-kit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gregrahn_tpch_kit_get_info() -> dict:
    """Return gregrahn/tpch-kit integration info for discovery/registry."""
    return {
        "name": "gregrahn/tpch-kit",
        "repo": "https://github.com/gregrahn/tpch-kit",
        "license": "unverified",
        "kind": "adapter",
        "available": _GREGRAHN_TPCH_KIT_AVAILABLE,
        "load_error": _GREGRAHN_TPCH_KIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gregrahn_tpch_kit_available",
            "gregrahn_tpch_kit_memory_add",
            "gregrahn_tpch_kit_memory_search",
        ],
    }


__all__ = [
    "is_gregrahn_tpch_kit_available",
    "gregrahn_tpch_kit_memory_add",
    "gregrahn_tpch_kit_memory_search",
    "gregrahn_tpch_kit_get_info",
]

if _GREGRAHN_TPCH_KIT_AVAILABLE:
    _logger.info("gregrahn/tpch-kit adapter configured")
else:
    _logger.debug("gregrahn/tpch-kit adapter not configured")
