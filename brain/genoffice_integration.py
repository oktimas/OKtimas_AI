"""genoffice integration for OKTIMAS.

genoffice (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/genspark-ai/genoffice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENOFFICE_URL',)
_GENOFFICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENOFFICE_ENDPOINT = _val
        break
_GENOFFICE_AVAILABLE = bool(_GENOFFICE_ENDPOINT)
_GENOFFICE_IMPORT_ERROR = None if _GENOFFICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the genoffice adapter"
)


_logger = logging.getLogger("oktimas.genoffice")


def is_genoffice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENOFFICE_AVAILABLE


def genoffice_memory_add(text: str, namespace: str = "genoffice") -> str:
    """Store a note in the OKTIMAS memory layer under the genoffice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genoffice_memory_search(query: str, namespace: str = "genoffice", k: int = 3) -> list:
    """Search OKTIMAS memory for genoffice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genoffice_get_info() -> dict:
    """Return genoffice integration info for discovery/registry."""
    return {
        "name": "genoffice",
        "repo": "https://github.com/genspark-ai/genoffice",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENOFFICE_AVAILABLE,
        "load_error": _GENOFFICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genoffice_available",
            "genoffice_memory_add",
            "genoffice_memory_search",
        ],
    }


__all__ = [
    "is_genoffice_available",
    "genoffice_memory_add",
    "genoffice_memory_search",
    "genoffice_get_info",
]

if _GENOFFICE_AVAILABLE:
    _logger.info("genoffice adapter configured")
else:
    _logger.debug("genoffice adapter not configured")
