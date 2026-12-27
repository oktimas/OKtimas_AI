"""mbj4668/pyang integration for OKTIMAS.

mbj4668/pyang (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mbj4668/pyang

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MBJ4668_PYANG_URL',)
_MBJ4668_PYANG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MBJ4668_PYANG_ENDPOINT = _val
        break
_MBJ4668_PYANG_AVAILABLE = bool(_MBJ4668_PYANG_ENDPOINT)
_MBJ4668_PYANG_IMPORT_ERROR = None if _MBJ4668_PYANG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mbj4668/pyang adapter"
)


_logger = logging.getLogger("oktimas.mbj4668_pyang")


def is_mbj4668_pyang_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MBJ4668_PYANG_AVAILABLE


def mbj4668_pyang_memory_add(text: str, namespace: str = "mbj4668_pyang") -> str:
    """Store a note in the OKTIMAS memory layer under the mbj4668/pyang namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mbj4668_pyang_memory_search(query: str, namespace: str = "mbj4668_pyang", k: int = 3) -> list:
    """Search OKTIMAS memory for mbj4668/pyang notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mbj4668_pyang_get_info() -> dict:
    """Return mbj4668/pyang integration info for discovery/registry."""
    return {
        "name": "mbj4668/pyang",
        "repo": "https://github.com/mbj4668/pyang",
        "license": "unverified",
        "kind": "adapter",
        "available": _MBJ4668_PYANG_AVAILABLE,
        "load_error": _MBJ4668_PYANG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mbj4668_pyang_available",
            "mbj4668_pyang_memory_add",
            "mbj4668_pyang_memory_search",
        ],
    }


__all__ = [
    "is_mbj4668_pyang_available",
    "mbj4668_pyang_memory_add",
    "mbj4668_pyang_memory_search",
    "mbj4668_pyang_get_info",
]

if _MBJ4668_PYANG_AVAILABLE:
    _logger.info("mbj4668/pyang adapter configured")
else:
    _logger.debug("mbj4668/pyang adapter not configured")
