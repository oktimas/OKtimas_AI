"""MetaVoice integration for OKTIMAS.

MetaVoice (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/metavoiceio/metavoice-src

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('METAVOICE_URL',)
_METAVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _METAVOICE_ENDPOINT = _val
        break
_METAVOICE_AVAILABLE = bool(_METAVOICE_ENDPOINT)
_METAVOICE_IMPORT_ERROR = None if _METAVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MetaVoice adapter"
)


_logger = logging.getLogger("oktimas.metavoice")


def is_metavoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _METAVOICE_AVAILABLE


def metavoice_memory_add(text: str, namespace: str = "metavoice") -> str:
    """Store a note in the OKTIMAS memory layer under the MetaVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metavoice_memory_search(query: str, namespace: str = "metavoice", k: int = 3) -> list:
    """Search OKTIMAS memory for MetaVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metavoice_get_info() -> dict:
    """Return MetaVoice integration info for discovery/registry."""
    return {
        "name": "MetaVoice",
        "repo": "https://github.com/metavoiceio/metavoice-src",
        "license": "unverified",
        "kind": "adapter",
        "available": _METAVOICE_AVAILABLE,
        "load_error": _METAVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_metavoice_available",
            "metavoice_memory_add",
            "metavoice_memory_search",
        ],
    }


__all__ = [
    "is_metavoice_available",
    "metavoice_memory_add",
    "metavoice_memory_search",
    "metavoice_get_info",
]

if _METAVOICE_AVAILABLE:
    _logger.info("MetaVoice adapter configured")
else:
    _logger.debug("MetaVoice adapter not configured")
