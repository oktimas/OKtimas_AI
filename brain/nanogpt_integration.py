"""nanoGPT integration for OKTIMAS.

nanoGPT (MIT) [B178] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/karpathy/nanoGPT

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NANOGPT_DIR',)
_NANOGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NANOGPT_ENDPOINT = _val
        break
_NANOGPT_AVAILABLE = bool(_NANOGPT_ENDPOINT)
_NANOGPT_IMPORT_ERROR = None if _NANOGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nanoGPT adapter"
)


_logger = logging.getLogger("oktimas.nanogpt")


def is_nanogpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NANOGPT_AVAILABLE


def nanogpt_memory_add(text: str, namespace: str = "nanogpt") -> str:
    """Store a note in the OKTIMAS memory layer under the nanoGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nanogpt_memory_search(query: str, namespace: str = "nanogpt", k: int = 3) -> list:
    """Search OKTIMAS memory for nanoGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nanogpt_get_info() -> dict:
    """Return nanoGPT integration info for discovery/registry."""
    return {
        "name": "nanoGPT",
        "repo": "https://github.com/karpathy/nanoGPT",
        "license": "MIT",
        "kind": "adapter",
        "available": _NANOGPT_AVAILABLE,
        "load_error": _NANOGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nanogpt_available",
            "nanogpt_memory_add",
            "nanogpt_memory_search",
        ],
    }


__all__ = [
    "is_nanogpt_available",
    "nanogpt_memory_add",
    "nanogpt_memory_search",
    "nanogpt_get_info",
]

if _NANOGPT_AVAILABLE:
    _logger.info("nanoGPT adapter configured")
else:
    _logger.debug("nanoGPT adapter not configured")
