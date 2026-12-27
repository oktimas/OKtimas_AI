"""OpenCoder integration for OKTIMAS.

OpenCoder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opencoder-llm/opencoder-llm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCODER_URL',)
_OPENCODER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCODER_ENDPOINT = _val
        break
_OPENCODER_AVAILABLE = bool(_OPENCODER_ENDPOINT)
_OPENCODER_IMPORT_ERROR = None if _OPENCODER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCoder adapter"
)


_logger = logging.getLogger("oktimas.opencoder")


def is_opencoder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCODER_AVAILABLE


def opencoder_memory_add(text: str, namespace: str = "opencoder") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCoder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencoder_memory_search(query: str, namespace: str = "opencoder", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCoder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencoder_get_info() -> dict:
    """Return OpenCoder integration info for discovery/registry."""
    return {
        "name": "OpenCoder",
        "repo": "https://github.com/opencoder-llm/opencoder-llm",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCODER_AVAILABLE,
        "load_error": _OPENCODER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencoder_available",
            "opencoder_memory_add",
            "opencoder_memory_search",
        ],
    }


__all__ = [
    "is_opencoder_available",
    "opencoder_memory_add",
    "opencoder_memory_search",
    "opencoder_get_info",
]

if _OPENCODER_AVAILABLE:
    _logger.info("OpenCoder adapter configured")
else:
    _logger.debug("OpenCoder adapter not configured")
