"""kados/kados integration for OKTIMAS.

kados/kados (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kados/kados

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KADOS_KADOS_URL',)
_KADOS_KADOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KADOS_KADOS_ENDPOINT = _val
        break
_KADOS_KADOS_AVAILABLE = bool(_KADOS_KADOS_ENDPOINT)
_KADOS_KADOS_IMPORT_ERROR = None if _KADOS_KADOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kados/kados adapter"
)


_logger = logging.getLogger("oktimas.kados_kados")


def is_kados_kados_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KADOS_KADOS_AVAILABLE


def kados_kados_memory_add(text: str, namespace: str = "kados_kados") -> str:
    """Store a note in the OKTIMAS memory layer under the kados/kados namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kados_kados_memory_search(query: str, namespace: str = "kados_kados", k: int = 3) -> list:
    """Search OKTIMAS memory for kados/kados notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kados_kados_get_info() -> dict:
    """Return kados/kados integration info for discovery/registry."""
    return {
        "name": "kados/kados",
        "repo": "https://github.com/kados/kados",
        "license": "unverified",
        "kind": "adapter",
        "available": _KADOS_KADOS_AVAILABLE,
        "load_error": _KADOS_KADOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kados_kados_available",
            "kados_kados_memory_add",
            "kados_kados_memory_search",
        ],
    }


__all__ = [
    "is_kados_kados_available",
    "kados_kados_memory_add",
    "kados_kados_memory_search",
    "kados_kados_get_info",
]

if _KADOS_KADOS_AVAILABLE:
    _logger.info("kados/kados adapter configured")
else:
    _logger.debug("kados/kados adapter not configured")
