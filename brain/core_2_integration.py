"""LibreOffice Core integration for OKTIMAS.

LibreOffice Core (unverified) [653] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibreOffice/core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CORE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORE_2_ENDPOINT = _val
        break
_CORE_2_AVAILABLE = bool(_CORE_2_ENDPOINT)
_CORE_2_IMPORT_ERROR = None if _CORE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibreOffice Core adapter"
)


_logger = logging.getLogger("oktimas.core_2")


def is_core_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORE_2_AVAILABLE


def core_2_memory_add(text: str, namespace: str = "core_2") -> str:
    """Store a note in the OKTIMAS memory layer under the LibreOffice Core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def core_2_memory_search(query: str, namespace: str = "core_2", k: int = 3) -> list:
    """Search OKTIMAS memory for LibreOffice Core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def core_2_get_info() -> dict:
    """Return LibreOffice Core integration info for discovery/registry."""
    return {
        "name": "LibreOffice Core",
        "repo": "https://github.com/LibreOffice/core",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORE_2_AVAILABLE,
        "load_error": _CORE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_core_2_available",
            "core_2_memory_add",
            "core_2_memory_search",
        ],
    }


__all__ = [
    "is_core_2_available",
    "core_2_memory_add",
    "core_2_memory_search",
    "core_2_get_info",
]

if _CORE_2_AVAILABLE:
    _logger.info("LibreOffice Core adapter configured")
else:
    _logger.debug("LibreOffice Core adapter not configured")
