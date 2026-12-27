"""BorutaPy integration for OKTIMAS.

BorutaPy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scikit-learn-contrib/boruta_py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BORUTAPY_URL',)
_BORUTAPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BORUTAPY_ENDPOINT = _val
        break
_BORUTAPY_AVAILABLE = bool(_BORUTAPY_ENDPOINT)
_BORUTAPY_IMPORT_ERROR = None if _BORUTAPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BorutaPy adapter"
)


_logger = logging.getLogger("oktimas.borutapy")


def is_borutapy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BORUTAPY_AVAILABLE


def borutapy_memory_add(text: str, namespace: str = "borutapy") -> str:
    """Store a note in the OKTIMAS memory layer under the BorutaPy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def borutapy_memory_search(query: str, namespace: str = "borutapy", k: int = 3) -> list:
    """Search OKTIMAS memory for BorutaPy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def borutapy_get_info() -> dict:
    """Return BorutaPy integration info for discovery/registry."""
    return {
        "name": "BorutaPy",
        "repo": "https://github.com/scikit-learn-contrib/boruta_py",
        "license": "unverified",
        "kind": "adapter",
        "available": _BORUTAPY_AVAILABLE,
        "load_error": _BORUTAPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_borutapy_available",
            "borutapy_memory_add",
            "borutapy_memory_search",
        ],
    }


__all__ = [
    "is_borutapy_available",
    "borutapy_memory_add",
    "borutapy_memory_search",
    "borutapy_get_info",
]

if _BORUTAPY_AVAILABLE:
    _logger.info("BorutaPy adapter configured")
else:
    _logger.debug("BorutaPy adapter not configured")
