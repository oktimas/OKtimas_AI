"""llmgateway integration for OKTIMAS.

llmgateway (NOASSERTION) [130] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/theopenco/llmgateway

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLMGATEWAY_URL',)
_LLMGATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLMGATEWAY_ENDPOINT = _val
        break
_LLMGATEWAY_AVAILABLE = bool(_LLMGATEWAY_ENDPOINT)
_LLMGATEWAY_IMPORT_ERROR = None if _LLMGATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llmgateway adapter"
)


_logger = logging.getLogger("oktimas.llmgateway")


def is_llmgateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLMGATEWAY_AVAILABLE


def llmgateway_memory_add(text: str, namespace: str = "llmgateway") -> str:
    """Store a note in the OKTIMAS memory layer under the llmgateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llmgateway_memory_search(query: str, namespace: str = "llmgateway", k: int = 3) -> list:
    """Search OKTIMAS memory for llmgateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llmgateway_get_info() -> dict:
    """Return llmgateway integration info for discovery/registry."""
    return {
        "name": "llmgateway",
        "repo": "https://github.com/theopenco/llmgateway",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _LLMGATEWAY_AVAILABLE,
        "load_error": _LLMGATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llmgateway_available",
            "llmgateway_memory_add",
            "llmgateway_memory_search",
        ],
    }


__all__ = [
    "is_llmgateway_available",
    "llmgateway_memory_add",
    "llmgateway_memory_search",
    "llmgateway_get_info",
]

if _LLMGATEWAY_AVAILABLE:
    _logger.info("llmgateway adapter configured")
else:
    _logger.debug("llmgateway adapter not configured")
