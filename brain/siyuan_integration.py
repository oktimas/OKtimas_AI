"""SiYuan integration for OKTIMAS.

SiYuan (unverified) [746] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/siyuan-note/siyuan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SIYUAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIYUAN_ENDPOINT = _val
        break
_SIYUAN_AVAILABLE = bool(_SIYUAN_ENDPOINT)
_SIYUAN_IMPORT_ERROR = None if _SIYUAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SiYuan adapter"
)


_logger = logging.getLogger("oktimas.siyuan")


def is_siyuan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIYUAN_AVAILABLE


def siyuan_memory_add(text: str, namespace: str = "siyuan") -> str:
    """Store a note in the OKTIMAS memory layer under the SiYuan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def siyuan_memory_search(query: str, namespace: str = "siyuan", k: int = 3) -> list:
    """Search OKTIMAS memory for SiYuan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def siyuan_get_info() -> dict:
    """Return SiYuan integration info for discovery/registry."""
    return {
        "name": "SiYuan",
        "repo": "https://github.com/siyuan-note/siyuan",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIYUAN_AVAILABLE,
        "load_error": _SIYUAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_siyuan_available",
            "siyuan_memory_add",
            "siyuan_memory_search",
        ],
    }


__all__ = [
    "is_siyuan_available",
    "siyuan_memory_add",
    "siyuan_memory_search",
    "siyuan_get_info",
]

if _SIYUAN_AVAILABLE:
    _logger.info("SiYuan adapter configured")
else:
    _logger.debug("SiYuan adapter not configured")
