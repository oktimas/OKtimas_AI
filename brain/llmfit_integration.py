"""llmfit integration for OKTIMAS.

llmfit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AlexsJones/llmfit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLMFIT_URL',)
_LLMFIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLMFIT_ENDPOINT = _val
        break
_LLMFIT_AVAILABLE = bool(_LLMFIT_ENDPOINT)
_LLMFIT_IMPORT_ERROR = None if _LLMFIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llmfit adapter"
)


_logger = logging.getLogger("oktimas.llmfit")


def is_llmfit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLMFIT_AVAILABLE


def llmfit_memory_add(text: str, namespace: str = "llmfit") -> str:
    """Store a note in the OKTIMAS memory layer under the llmfit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llmfit_memory_search(query: str, namespace: str = "llmfit", k: int = 3) -> list:
    """Search OKTIMAS memory for llmfit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llmfit_get_info() -> dict:
    """Return llmfit integration info for discovery/registry."""
    return {
        "name": "llmfit",
        "repo": "https://github.com/AlexsJones/llmfit",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLMFIT_AVAILABLE,
        "load_error": _LLMFIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llmfit_available",
            "llmfit_memory_add",
            "llmfit_memory_search",
        ],
    }


__all__ = [
    "is_llmfit_available",
    "llmfit_memory_add",
    "llmfit_memory_search",
    "llmfit_get_info",
]

if _LLMFIT_AVAILABLE:
    _logger.info("llmfit adapter configured")
else:
    _logger.debug("llmfit adapter not configured")
