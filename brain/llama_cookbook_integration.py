"""llama-cookbook integration for OKTIMAS.

llama-cookbook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meta-llama/llama-cookbook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLAMA_COOKBOOK_URL',)
_LLAMA_COOKBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLAMA_COOKBOOK_ENDPOINT = _val
        break
_LLAMA_COOKBOOK_AVAILABLE = bool(_LLAMA_COOKBOOK_ENDPOINT)
_LLAMA_COOKBOOK_IMPORT_ERROR = None if _LLAMA_COOKBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llama-cookbook adapter"
)


_logger = logging.getLogger("oktimas.llama_cookbook")


def is_llama_cookbook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLAMA_COOKBOOK_AVAILABLE


def llama_cookbook_memory_add(text: str, namespace: str = "llama_cookbook") -> str:
    """Store a note in the OKTIMAS memory layer under the llama-cookbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_cookbook_memory_search(query: str, namespace: str = "llama_cookbook", k: int = 3) -> list:
    """Search OKTIMAS memory for llama-cookbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_cookbook_get_info() -> dict:
    """Return llama-cookbook integration info for discovery/registry."""
    return {
        "name": "llama-cookbook",
        "repo": "https://github.com/meta-llama/llama-cookbook",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLAMA_COOKBOOK_AVAILABLE,
        "load_error": _LLAMA_COOKBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llama_cookbook_available",
            "llama_cookbook_memory_add",
            "llama_cookbook_memory_search",
        ],
    }


__all__ = [
    "is_llama_cookbook_available",
    "llama_cookbook_memory_add",
    "llama_cookbook_memory_search",
    "llama_cookbook_get_info",
]

if _LLAMA_COOKBOOK_AVAILABLE:
    _logger.info("llama-cookbook adapter configured")
else:
    _logger.debug("llama-cookbook adapter not configured")
