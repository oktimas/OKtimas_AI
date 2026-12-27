"""quran-json integration for OKTIMAS.

quran-json (unverified) [1408] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/risan/quran-json

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QURAN_JSON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QURAN_JSON_ENDPOINT = _val
        break
_QURAN_JSON_AVAILABLE = bool(_QURAN_JSON_ENDPOINT)
_QURAN_JSON_IMPORT_ERROR = None if _QURAN_JSON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the quran-json adapter"
)


_logger = logging.getLogger("oktimas.quran_json")


def is_quran_json_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QURAN_JSON_AVAILABLE


def quran_json_memory_add(text: str, namespace: str = "quran_json") -> str:
    """Store a note in the OKTIMAS memory layer under the quran-json namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quran_json_memory_search(query: str, namespace: str = "quran_json", k: int = 3) -> list:
    """Search OKTIMAS memory for quran-json notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quran_json_get_info() -> dict:
    """Return quran-json integration info for discovery/registry."""
    return {
        "name": "quran-json",
        "repo": "https://github.com/risan/quran-json",
        "license": "unverified",
        "kind": "adapter",
        "available": _QURAN_JSON_AVAILABLE,
        "load_error": _QURAN_JSON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_quran_json_available",
            "quran_json_memory_add",
            "quran_json_memory_search",
        ],
    }


__all__ = [
    "is_quran_json_available",
    "quran_json_memory_add",
    "quran_json_memory_search",
    "quran_json_get_info",
]

if _QURAN_JSON_AVAILABLE:
    _logger.info("quran-json adapter configured")
else:
    _logger.debug("quran-json adapter not configured")
