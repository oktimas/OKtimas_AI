"""Bahmni integration for OKTIMAS.

Bahmni (unverified) [946] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Bahmni/bahmni-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BAHMNI_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAHMNI_CORE_ENDPOINT = _val
        break
_BAHMNI_CORE_AVAILABLE = bool(_BAHMNI_CORE_ENDPOINT)
_BAHMNI_CORE_IMPORT_ERROR = None if _BAHMNI_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bahmni adapter"
)


_logger = logging.getLogger("oktimas.bahmni_core")


def is_bahmni_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAHMNI_CORE_AVAILABLE


def bahmni_core_memory_add(text: str, namespace: str = "bahmni_core") -> str:
    """Store a note in the OKTIMAS memory layer under the Bahmni namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bahmni_core_memory_search(query: str, namespace: str = "bahmni_core", k: int = 3) -> list:
    """Search OKTIMAS memory for Bahmni notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bahmni_core_get_info() -> dict:
    """Return Bahmni integration info for discovery/registry."""
    return {
        "name": "Bahmni",
        "repo": "https://github.com/Bahmni/bahmni-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _BAHMNI_CORE_AVAILABLE,
        "load_error": _BAHMNI_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bahmni_core_available",
            "bahmni_core_memory_add",
            "bahmni_core_memory_search",
        ],
    }


__all__ = [
    "is_bahmni_core_available",
    "bahmni_core_memory_add",
    "bahmni_core_memory_search",
    "bahmni_core_get_info",
]

if _BAHMNI_CORE_AVAILABLE:
    _logger.info("Bahmni adapter configured")
else:
    _logger.debug("Bahmni adapter not configured")
