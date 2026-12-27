"""kgretzky/evilginx2 integration for OKTIMAS.

kgretzky/evilginx2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kgretzky/evilginx2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KGRETZKY_EVILGINX2_URL',)
_KGRETZKY_EVILGINX2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KGRETZKY_EVILGINX2_ENDPOINT = _val
        break
_KGRETZKY_EVILGINX2_AVAILABLE = bool(_KGRETZKY_EVILGINX2_ENDPOINT)
_KGRETZKY_EVILGINX2_IMPORT_ERROR = None if _KGRETZKY_EVILGINX2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kgretzky/evilginx2 adapter"
)


_logger = logging.getLogger("oktimas.kgretzky_evilginx2")


def is_kgretzky_evilginx2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KGRETZKY_EVILGINX2_AVAILABLE


def kgretzky_evilginx2_memory_add(text: str, namespace: str = "kgretzky_evilginx2") -> str:
    """Store a note in the OKTIMAS memory layer under the kgretzky/evilginx2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kgretzky_evilginx2_memory_search(query: str, namespace: str = "kgretzky_evilginx2", k: int = 3) -> list:
    """Search OKTIMAS memory for kgretzky/evilginx2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kgretzky_evilginx2_get_info() -> dict:
    """Return kgretzky/evilginx2 integration info for discovery/registry."""
    return {
        "name": "kgretzky/evilginx2",
        "repo": "https://github.com/kgretzky/evilginx2",
        "license": "unverified",
        "kind": "adapter",
        "available": _KGRETZKY_EVILGINX2_AVAILABLE,
        "load_error": _KGRETZKY_EVILGINX2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kgretzky_evilginx2_available",
            "kgretzky_evilginx2_memory_add",
            "kgretzky_evilginx2_memory_search",
        ],
    }


__all__ = [
    "is_kgretzky_evilginx2_available",
    "kgretzky_evilginx2_memory_add",
    "kgretzky_evilginx2_memory_search",
    "kgretzky_evilginx2_get_info",
]

if _KGRETZKY_EVILGINX2_AVAILABLE:
    _logger.info("kgretzky/evilginx2 adapter configured")
else:
    _logger.debug("kgretzky/evilginx2 adapter not configured")
