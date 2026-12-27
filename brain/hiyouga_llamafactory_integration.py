"""LlamaFactory integration for OKTIMAS.

LlamaFactory (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hiyouga/llamafactory

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIYOUGA_LLAMAFACTORY_URL',)
_HIYOUGA_LLAMAFACTORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIYOUGA_LLAMAFACTORY_ENDPOINT = _val
        break
_HIYOUGA_LLAMAFACTORY_AVAILABLE = bool(_HIYOUGA_LLAMAFACTORY_ENDPOINT)
_HIYOUGA_LLAMAFACTORY_IMPORT_ERROR = None if _HIYOUGA_LLAMAFACTORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LlamaFactory adapter"
)


_logger = logging.getLogger("oktimas.hiyouga_llamafactory")


def is_hiyouga_llamafactory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIYOUGA_LLAMAFACTORY_AVAILABLE


def hiyouga_llamafactory_memory_add(text: str, namespace: str = "hiyouga_llamafactory") -> str:
    """Store a note in the OKTIMAS memory layer under the LlamaFactory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hiyouga_llamafactory_memory_search(query: str, namespace: str = "hiyouga_llamafactory", k: int = 3) -> list:
    """Search OKTIMAS memory for LlamaFactory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hiyouga_llamafactory_get_info() -> dict:
    """Return LlamaFactory integration info for discovery/registry."""
    return {
        "name": "LlamaFactory",
        "repo": "https://github.com/hiyouga/llamafactory",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HIYOUGA_LLAMAFACTORY_AVAILABLE,
        "load_error": _HIYOUGA_LLAMAFACTORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hiyouga_llamafactory_available",
            "hiyouga_llamafactory_memory_add",
            "hiyouga_llamafactory_memory_search",
        ],
    }


__all__ = [
    "is_hiyouga_llamafactory_available",
    "hiyouga_llamafactory_memory_add",
    "hiyouga_llamafactory_memory_search",
    "hiyouga_llamafactory_get_info",
]

if _HIYOUGA_LLAMAFACTORY_AVAILABLE:
    _logger.info("LlamaFactory adapter configured")
else:
    _logger.debug("LlamaFactory adapter not configured")
