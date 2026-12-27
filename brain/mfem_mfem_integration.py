"""mfem/mfem integration for OKTIMAS.

mfem/mfem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mfem/mfem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MFEM_MFEM_URL',)
_MFEM_MFEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MFEM_MFEM_ENDPOINT = _val
        break
_MFEM_MFEM_AVAILABLE = bool(_MFEM_MFEM_ENDPOINT)
_MFEM_MFEM_IMPORT_ERROR = None if _MFEM_MFEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mfem/mfem adapter"
)


_logger = logging.getLogger("oktimas.mfem_mfem")


def is_mfem_mfem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MFEM_MFEM_AVAILABLE


def mfem_mfem_memory_add(text: str, namespace: str = "mfem_mfem") -> str:
    """Store a note in the OKTIMAS memory layer under the mfem/mfem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mfem_mfem_memory_search(query: str, namespace: str = "mfem_mfem", k: int = 3) -> list:
    """Search OKTIMAS memory for mfem/mfem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mfem_mfem_get_info() -> dict:
    """Return mfem/mfem integration info for discovery/registry."""
    return {
        "name": "mfem/mfem",
        "repo": "https://github.com/mfem/mfem",
        "license": "unverified",
        "kind": "adapter",
        "available": _MFEM_MFEM_AVAILABLE,
        "load_error": _MFEM_MFEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mfem_mfem_available",
            "mfem_mfem_memory_add",
            "mfem_mfem_memory_search",
        ],
    }


__all__ = [
    "is_mfem_mfem_available",
    "mfem_mfem_memory_add",
    "mfem_mfem_memory_search",
    "mfem_mfem_get_info",
]

if _MFEM_MFEM_AVAILABLE:
    _logger.info("mfem/mfem adapter configured")
else:
    _logger.debug("mfem/mfem adapter not configured")
