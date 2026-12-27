"""Rocicorp Mono (Zero) integration for OKTIMAS.

Rocicorp Mono (Zero) (unverified) [433] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rocicorp/mono

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROCICORP_MONO_ZERO_URL',)
_ROCICORP_MONO_ZERO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROCICORP_MONO_ZERO_ENDPOINT = _val
        break
_ROCICORP_MONO_ZERO_AVAILABLE = bool(_ROCICORP_MONO_ZERO_ENDPOINT)
_ROCICORP_MONO_ZERO_IMPORT_ERROR = None if _ROCICORP_MONO_ZERO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rocicorp Mono (Zero) adapter"
)


_logger = logging.getLogger("oktimas.rocicorp_mono_zero")


def is_rocicorp_mono_zero_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROCICORP_MONO_ZERO_AVAILABLE


def rocicorp_mono_zero_memory_add(text: str, namespace: str = "rocicorp_mono_zero") -> str:
    """Store a note in the OKTIMAS memory layer under the Rocicorp Mono (Zero) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rocicorp_mono_zero_memory_search(query: str, namespace: str = "rocicorp_mono_zero", k: int = 3) -> list:
    """Search OKTIMAS memory for Rocicorp Mono (Zero) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rocicorp_mono_zero_get_info() -> dict:
    """Return Rocicorp Mono (Zero) integration info for discovery/registry."""
    return {
        "name": "Rocicorp Mono (Zero)",
        "repo": "https://github.com/rocicorp/mono",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROCICORP_MONO_ZERO_AVAILABLE,
        "load_error": _ROCICORP_MONO_ZERO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rocicorp_mono_zero_available",
            "rocicorp_mono_zero_memory_add",
            "rocicorp_mono_zero_memory_search",
        ],
    }


__all__ = [
    "is_rocicorp_mono_zero_available",
    "rocicorp_mono_zero_memory_add",
    "rocicorp_mono_zero_memory_search",
    "rocicorp_mono_zero_get_info",
]

if _ROCICORP_MONO_ZERO_AVAILABLE:
    _logger.info("Rocicorp Mono (Zero) adapter configured")
else:
    _logger.debug("Rocicorp Mono (Zero) adapter not configured")
