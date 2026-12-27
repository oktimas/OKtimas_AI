"""BigVGAN integration for OKTIMAS.

BigVGAN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvidia/bigvgan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIGVGAN_URL',)
_BIGVGAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIGVGAN_ENDPOINT = _val
        break
_BIGVGAN_AVAILABLE = bool(_BIGVGAN_ENDPOINT)
_BIGVGAN_IMPORT_ERROR = None if _BIGVGAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BigVGAN adapter"
)


_logger = logging.getLogger("oktimas.bigvgan")


def is_bigvgan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIGVGAN_AVAILABLE


def bigvgan_memory_add(text: str, namespace: str = "bigvgan") -> str:
    """Store a note in the OKTIMAS memory layer under the BigVGAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bigvgan_memory_search(query: str, namespace: str = "bigvgan", k: int = 3) -> list:
    """Search OKTIMAS memory for BigVGAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bigvgan_get_info() -> dict:
    """Return BigVGAN integration info for discovery/registry."""
    return {
        "name": "BigVGAN",
        "repo": "https://github.com/nvidia/bigvgan",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIGVGAN_AVAILABLE,
        "load_error": _BIGVGAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bigvgan_available",
            "bigvgan_memory_add",
            "bigvgan_memory_search",
        ],
    }


__all__ = [
    "is_bigvgan_available",
    "bigvgan_memory_add",
    "bigvgan_memory_search",
    "bigvgan_get_info",
]

if _BIGVGAN_AVAILABLE:
    _logger.info("BigVGAN adapter configured")
else:
    _logger.debug("BigVGAN adapter not configured")
