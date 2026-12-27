"""Fluent Bit integration for OKTIMAS.

Fluent Bit (unverified) [398] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fluent/fluent-bit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FLUENT_BIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLUENT_BIT_ENDPOINT = _val
        break
_FLUENT_BIT_AVAILABLE = bool(_FLUENT_BIT_ENDPOINT)
_FLUENT_BIT_IMPORT_ERROR = None if _FLUENT_BIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Fluent Bit adapter"
)


_logger = logging.getLogger("oktimas.fluent_bit")


def is_fluent_bit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLUENT_BIT_AVAILABLE


def fluent_bit_memory_add(text: str, namespace: str = "fluent_bit") -> str:
    """Store a note in the OKTIMAS memory layer under the Fluent Bit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fluent_bit_memory_search(query: str, namespace: str = "fluent_bit", k: int = 3) -> list:
    """Search OKTIMAS memory for Fluent Bit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fluent_bit_get_info() -> dict:
    """Return Fluent Bit integration info for discovery/registry."""
    return {
        "name": "Fluent Bit",
        "repo": "https://github.com/fluent/fluent-bit",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLUENT_BIT_AVAILABLE,
        "load_error": _FLUENT_BIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fluent_bit_available",
            "fluent_bit_memory_add",
            "fluent_bit_memory_search",
        ],
    }


__all__ = [
    "is_fluent_bit_available",
    "fluent_bit_memory_add",
    "fluent_bit_memory_search",
    "fluent_bit_get_info",
]

if _FLUENT_BIT_AVAILABLE:
    _logger.info("Fluent Bit adapter configured")
else:
    _logger.debug("Fluent Bit adapter not configured")
