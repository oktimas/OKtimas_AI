"""inaturalist/iNaturalistAndroid integration for OKTIMAS.

inaturalist/iNaturalistAndroid (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inaturalist/iNaturalistAndroid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INATURALIST_INATURALISTANDROID_URL',)
_INATURALIST_INATURALISTANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INATURALIST_INATURALISTANDROID_ENDPOINT = _val
        break
_INATURALIST_INATURALISTANDROID_AVAILABLE = bool(_INATURALIST_INATURALISTANDROID_ENDPOINT)
_INATURALIST_INATURALISTANDROID_IMPORT_ERROR = None if _INATURALIST_INATURALISTANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inaturalist/iNaturalistAndroid adapter"
)


_logger = logging.getLogger("oktimas.inaturalist_inaturalistandroid")


def is_inaturalist_inaturalistandroid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INATURALIST_INATURALISTANDROID_AVAILABLE


def inaturalist_inaturalistandroid_memory_add(text: str, namespace: str = "inaturalist_inaturalistandroid") -> str:
    """Store a note in the OKTIMAS memory layer under the inaturalist/iNaturalistAndroid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inaturalist_inaturalistandroid_memory_search(query: str, namespace: str = "inaturalist_inaturalistandroid", k: int = 3) -> list:
    """Search OKTIMAS memory for inaturalist/iNaturalistAndroid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inaturalist_inaturalistandroid_get_info() -> dict:
    """Return inaturalist/iNaturalistAndroid integration info for discovery/registry."""
    return {
        "name": "inaturalist/iNaturalistAndroid",
        "repo": "https://github.com/inaturalist/iNaturalistAndroid",
        "license": "unverified",
        "kind": "adapter",
        "available": _INATURALIST_INATURALISTANDROID_AVAILABLE,
        "load_error": _INATURALIST_INATURALISTANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inaturalist_inaturalistandroid_available",
            "inaturalist_inaturalistandroid_memory_add",
            "inaturalist_inaturalistandroid_memory_search",
        ],
    }


__all__ = [
    "is_inaturalist_inaturalistandroid_available",
    "inaturalist_inaturalistandroid_memory_add",
    "inaturalist_inaturalistandroid_memory_search",
    "inaturalist_inaturalistandroid_get_info",
]

if _INATURALIST_INATURALISTANDROID_AVAILABLE:
    _logger.info("inaturalist/iNaturalistAndroid adapter configured")
else:
    _logger.debug("inaturalist/iNaturalistAndroid adapter not configured")
