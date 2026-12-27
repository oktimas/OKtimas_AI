"""qelectrotech/qelectrotech-source-mirror integration for OKTIMAS.

qelectrotech/qelectrotech-source-mirror (unverified) [1255] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qelectrotech/qelectrotech-source-mirror

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QELECTROTECH_SOURCE_MIRROR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QELECTROTECH_SOURCE_MIRROR_ENDPOINT = _val
        break
_QELECTROTECH_SOURCE_MIRROR_AVAILABLE = bool(_QELECTROTECH_SOURCE_MIRROR_ENDPOINT)
_QELECTROTECH_SOURCE_MIRROR_IMPORT_ERROR = None if _QELECTROTECH_SOURCE_MIRROR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the qelectrotech/qelectrotech-source-mirror adapter"
)


_logger = logging.getLogger("oktimas.qelectrotech_source_mirror")


def is_qelectrotech_source_mirror_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QELECTROTECH_SOURCE_MIRROR_AVAILABLE


def qelectrotech_source_mirror_memory_add(text: str, namespace: str = "qelectrotech_source_mirror") -> str:
    """Store a note in the OKTIMAS memory layer under the qelectrotech/qelectrotech-source-mirror namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qelectrotech_source_mirror_memory_search(query: str, namespace: str = "qelectrotech_source_mirror", k: int = 3) -> list:
    """Search OKTIMAS memory for qelectrotech/qelectrotech-source-mirror notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qelectrotech_source_mirror_get_info() -> dict:
    """Return qelectrotech/qelectrotech-source-mirror integration info for discovery/registry."""
    return {
        "name": "qelectrotech/qelectrotech-source-mirror",
        "repo": "https://github.com/qelectrotech/qelectrotech-source-mirror",
        "license": "unverified",
        "kind": "adapter",
        "available": _QELECTROTECH_SOURCE_MIRROR_AVAILABLE,
        "load_error": _QELECTROTECH_SOURCE_MIRROR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qelectrotech_source_mirror_available",
            "qelectrotech_source_mirror_memory_add",
            "qelectrotech_source_mirror_memory_search",
        ],
    }


__all__ = [
    "is_qelectrotech_source_mirror_available",
    "qelectrotech_source_mirror_memory_add",
    "qelectrotech_source_mirror_memory_search",
    "qelectrotech_source_mirror_get_info",
]

if _QELECTROTECH_SOURCE_MIRROR_AVAILABLE:
    _logger.info("qelectrotech/qelectrotech-source-mirror adapter configured")
else:
    _logger.debug("qelectrotech/qelectrotech-source-mirror adapter not configured")
