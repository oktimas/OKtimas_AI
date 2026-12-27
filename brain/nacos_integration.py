"""nacos integration for OKTIMAS.

nacos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/nacos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NACOS_URL',)
_NACOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NACOS_ENDPOINT = _val
        break
_NACOS_AVAILABLE = bool(_NACOS_ENDPOINT)
_NACOS_IMPORT_ERROR = None if _NACOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nacos adapter"
)


_logger = logging.getLogger("oktimas.nacos")


def is_nacos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NACOS_AVAILABLE


def nacos_memory_add(text: str, namespace: str = "nacos") -> str:
    """Store a note in the OKTIMAS memory layer under the nacos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nacos_memory_search(query: str, namespace: str = "nacos", k: int = 3) -> list:
    """Search OKTIMAS memory for nacos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nacos_get_info() -> dict:
    """Return nacos integration info for discovery/registry."""
    return {
        "name": "nacos",
        "repo": "https://github.com/alibaba/nacos",
        "license": "unverified",
        "kind": "adapter",
        "available": _NACOS_AVAILABLE,
        "load_error": _NACOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nacos_available",
            "nacos_memory_add",
            "nacos_memory_search",
        ],
    }


__all__ = [
    "is_nacos_available",
    "nacos_memory_add",
    "nacos_memory_search",
    "nacos_get_info",
]

if _NACOS_AVAILABLE:
    _logger.info("nacos adapter configured")
else:
    _logger.debug("nacos adapter not configured")
