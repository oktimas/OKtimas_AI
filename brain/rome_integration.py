"""rome integration for OKTIMAS.

rome (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rome-os/rome

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROME_URL',)
_ROME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROME_ENDPOINT = _val
        break
_ROME_AVAILABLE = bool(_ROME_ENDPOINT)
_ROME_IMPORT_ERROR = None if _ROME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rome adapter"
)


_logger = logging.getLogger("oktimas.rome")


def is_rome_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROME_AVAILABLE


def rome_memory_add(text: str, namespace: str = "rome") -> str:
    """Store a note in the OKTIMAS memory layer under the rome namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rome_memory_search(query: str, namespace: str = "rome", k: int = 3) -> list:
    """Search OKTIMAS memory for rome notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rome_get_info() -> dict:
    """Return rome integration info for discovery/registry."""
    return {
        "name": "rome",
        "repo": "https://github.com/rome-os/rome",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROME_AVAILABLE,
        "load_error": _ROME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rome_available",
            "rome_memory_add",
            "rome_memory_search",
        ],
    }


__all__ = [
    "is_rome_available",
    "rome_memory_add",
    "rome_memory_search",
    "rome_get_info",
]

if _ROME_AVAILABLE:
    _logger.info("rome adapter configured")
else:
    _logger.debug("rome adapter not configured")
