"""lemo-opuscar integration for OKTIMAS.

lemo-opuscar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lemomo-ai/lemo-opuscar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEMO_OPUSCAR_URL',)
_LEMO_OPUSCAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEMO_OPUSCAR_ENDPOINT = _val
        break
_LEMO_OPUSCAR_AVAILABLE = bool(_LEMO_OPUSCAR_ENDPOINT)
_LEMO_OPUSCAR_IMPORT_ERROR = None if _LEMO_OPUSCAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lemo-opuscar adapter"
)


_logger = logging.getLogger("oktimas.lemo_opuscar")


def is_lemo_opuscar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEMO_OPUSCAR_AVAILABLE


def lemo_opuscar_memory_add(text: str, namespace: str = "lemo_opuscar") -> str:
    """Store a note in the OKTIMAS memory layer under the lemo-opuscar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lemo_opuscar_memory_search(query: str, namespace: str = "lemo_opuscar", k: int = 3) -> list:
    """Search OKTIMAS memory for lemo-opuscar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lemo_opuscar_get_info() -> dict:
    """Return lemo-opuscar integration info for discovery/registry."""
    return {
        "name": "lemo-opuscar",
        "repo": "https://github.com/lemomo-ai/lemo-opuscar",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEMO_OPUSCAR_AVAILABLE,
        "load_error": _LEMO_OPUSCAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lemo_opuscar_available",
            "lemo_opuscar_memory_add",
            "lemo_opuscar_memory_search",
        ],
    }


__all__ = [
    "is_lemo_opuscar_available",
    "lemo_opuscar_memory_add",
    "lemo_opuscar_memory_search",
    "lemo_opuscar_get_info",
]

if _LEMO_OPUSCAR_AVAILABLE:
    _logger.info("lemo-opuscar adapter configured")
else:
    _logger.debug("lemo-opuscar adapter not configured")
