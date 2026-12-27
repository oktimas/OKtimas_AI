"""xiaobei integration for OKTIMAS.

xiaobei (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/teamwiseflow/xiaobei

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XIAOBEI_URL',)
_XIAOBEI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XIAOBEI_ENDPOINT = _val
        break
_XIAOBEI_AVAILABLE = bool(_XIAOBEI_ENDPOINT)
_XIAOBEI_IMPORT_ERROR = None if _XIAOBEI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xiaobei adapter"
)


_logger = logging.getLogger("oktimas.xiaobei")


def is_xiaobei_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XIAOBEI_AVAILABLE


def xiaobei_memory_add(text: str, namespace: str = "xiaobei") -> str:
    """Store a note in the OKTIMAS memory layer under the xiaobei namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xiaobei_memory_search(query: str, namespace: str = "xiaobei", k: int = 3) -> list:
    """Search OKTIMAS memory for xiaobei notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xiaobei_get_info() -> dict:
    """Return xiaobei integration info for discovery/registry."""
    return {
        "name": "xiaobei",
        "repo": "https://github.com/teamwiseflow/xiaobei",
        "license": "unverified",
        "kind": "adapter",
        "available": _XIAOBEI_AVAILABLE,
        "load_error": _XIAOBEI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xiaobei_available",
            "xiaobei_memory_add",
            "xiaobei_memory_search",
        ],
    }


__all__ = [
    "is_xiaobei_available",
    "xiaobei_memory_add",
    "xiaobei_memory_search",
    "xiaobei_get_info",
]

if _XIAOBEI_AVAILABLE:
    _logger.info("xiaobei adapter configured")
else:
    _logger.debug("xiaobei adapter not configured")
