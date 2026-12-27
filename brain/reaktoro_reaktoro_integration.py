"""reaktoro/reaktoro integration for OKTIMAS.

reaktoro/reaktoro (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/reaktoro/reaktoro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REAKTORO_REAKTORO_URL',)
_REAKTORO_REAKTORO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REAKTORO_REAKTORO_ENDPOINT = _val
        break
_REAKTORO_REAKTORO_AVAILABLE = bool(_REAKTORO_REAKTORO_ENDPOINT)
_REAKTORO_REAKTORO_IMPORT_ERROR = None if _REAKTORO_REAKTORO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the reaktoro/reaktoro adapter"
)


_logger = logging.getLogger("oktimas.reaktoro_reaktoro")


def is_reaktoro_reaktoro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REAKTORO_REAKTORO_AVAILABLE


def reaktoro_reaktoro_memory_add(text: str, namespace: str = "reaktoro_reaktoro") -> str:
    """Store a note in the OKTIMAS memory layer under the reaktoro/reaktoro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reaktoro_reaktoro_memory_search(query: str, namespace: str = "reaktoro_reaktoro", k: int = 3) -> list:
    """Search OKTIMAS memory for reaktoro/reaktoro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reaktoro_reaktoro_get_info() -> dict:
    """Return reaktoro/reaktoro integration info for discovery/registry."""
    return {
        "name": "reaktoro/reaktoro",
        "repo": "https://github.com/reaktoro/reaktoro",
        "license": "unverified",
        "kind": "adapter",
        "available": _REAKTORO_REAKTORO_AVAILABLE,
        "load_error": _REAKTORO_REAKTORO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reaktoro_reaktoro_available",
            "reaktoro_reaktoro_memory_add",
            "reaktoro_reaktoro_memory_search",
        ],
    }


__all__ = [
    "is_reaktoro_reaktoro_available",
    "reaktoro_reaktoro_memory_add",
    "reaktoro_reaktoro_memory_search",
    "reaktoro_reaktoro_get_info",
]

if _REAKTORO_REAKTORO_AVAILABLE:
    _logger.info("reaktoro/reaktoro adapter configured")
else:
    _logger.debug("reaktoro/reaktoro adapter not configured")
