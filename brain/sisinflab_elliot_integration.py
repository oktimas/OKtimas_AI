"""sisinflab/elliot integration for OKTIMAS.

sisinflab/elliot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sisinflab/elliot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SISINFLAB_ELLIOT_URL',)
_SISINFLAB_ELLIOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SISINFLAB_ELLIOT_ENDPOINT = _val
        break
_SISINFLAB_ELLIOT_AVAILABLE = bool(_SISINFLAB_ELLIOT_ENDPOINT)
_SISINFLAB_ELLIOT_IMPORT_ERROR = None if _SISINFLAB_ELLIOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sisinflab/elliot adapter"
)


_logger = logging.getLogger("oktimas.sisinflab_elliot")


def is_sisinflab_elliot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SISINFLAB_ELLIOT_AVAILABLE


def sisinflab_elliot_memory_add(text: str, namespace: str = "sisinflab_elliot") -> str:
    """Store a note in the OKTIMAS memory layer under the sisinflab/elliot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sisinflab_elliot_memory_search(query: str, namespace: str = "sisinflab_elliot", k: int = 3) -> list:
    """Search OKTIMAS memory for sisinflab/elliot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sisinflab_elliot_get_info() -> dict:
    """Return sisinflab/elliot integration info for discovery/registry."""
    return {
        "name": "sisinflab/elliot",
        "repo": "https://github.com/sisinflab/elliot",
        "license": "unverified",
        "kind": "adapter",
        "available": _SISINFLAB_ELLIOT_AVAILABLE,
        "load_error": _SISINFLAB_ELLIOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sisinflab_elliot_available",
            "sisinflab_elliot_memory_add",
            "sisinflab_elliot_memory_search",
        ],
    }


__all__ = [
    "is_sisinflab_elliot_available",
    "sisinflab_elliot_memory_add",
    "sisinflab_elliot_memory_search",
    "sisinflab_elliot_get_info",
]

if _SISINFLAB_ELLIOT_AVAILABLE:
    _logger.info("sisinflab/elliot adapter configured")
else:
    _logger.debug("sisinflab/elliot adapter not configured")
