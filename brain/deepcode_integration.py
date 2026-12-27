"""DeepCode integration for OKTIMAS.

DeepCode (MIT) [20] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HKUDS/DeepCode

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPCODE_URL',)
_DEEPCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPCODE_ENDPOINT = _val
        break
_DEEPCODE_AVAILABLE = bool(_DEEPCODE_ENDPOINT)
_DEEPCODE_IMPORT_ERROR = None if _DEEPCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepCode adapter"
)


_logger = logging.getLogger("oktimas.deepcode")


def is_deepcode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPCODE_AVAILABLE


def deepcode_memory_add(text: str, namespace: str = "deepcode") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepCode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepcode_memory_search(query: str, namespace: str = "deepcode", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepCode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepcode_get_info() -> dict:
    """Return DeepCode integration info for discovery/registry."""
    return {
        "name": "DeepCode",
        "repo": "https://github.com/HKUDS/DeepCode",
        "license": "MIT",
        "kind": "adapter",
        "available": _DEEPCODE_AVAILABLE,
        "load_error": _DEEPCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepcode_available",
            "deepcode_memory_add",
            "deepcode_memory_search",
        ],
    }


__all__ = [
    "is_deepcode_available",
    "deepcode_memory_add",
    "deepcode_memory_search",
    "deepcode_get_info",
]

if _DEEPCODE_AVAILABLE:
    _logger.info("DeepCode adapter configured")
else:
    _logger.debug("DeepCode adapter not configured")
