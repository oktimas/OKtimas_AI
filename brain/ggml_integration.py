"""ggml integration for OKTIMAS.

ggml (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ggml-org/ggml

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GGML_URL',)
_GGML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GGML_ENDPOINT = _val
        break
_GGML_AVAILABLE = bool(_GGML_ENDPOINT)
_GGML_IMPORT_ERROR = None if _GGML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ggml adapter"
)


_logger = logging.getLogger("oktimas.ggml")


def is_ggml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GGML_AVAILABLE


def ggml_memory_add(text: str, namespace: str = "ggml") -> str:
    """Store a note in the OKTIMAS memory layer under the ggml namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ggml_memory_search(query: str, namespace: str = "ggml", k: int = 3) -> list:
    """Search OKTIMAS memory for ggml notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ggml_get_info() -> dict:
    """Return ggml integration info for discovery/registry."""
    return {
        "name": "ggml",
        "repo": "https://github.com/ggml-org/ggml",
        "license": "unverified",
        "kind": "adapter",
        "available": _GGML_AVAILABLE,
        "load_error": _GGML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ggml_available",
            "ggml_memory_add",
            "ggml_memory_search",
        ],
    }


__all__ = [
    "is_ggml_available",
    "ggml_memory_add",
    "ggml_memory_search",
    "ggml_get_info",
]

if _GGML_AVAILABLE:
    _logger.info("ggml adapter configured")
else:
    _logger.debug("ggml adapter not configured")
