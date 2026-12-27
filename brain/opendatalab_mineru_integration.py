"""MinerU integration for OKTIMAS.

MinerU (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opendatalab/mineru

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENDATALAB_MINERU_URL',)
_OPENDATALAB_MINERU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENDATALAB_MINERU_ENDPOINT = _val
        break
_OPENDATALAB_MINERU_AVAILABLE = bool(_OPENDATALAB_MINERU_ENDPOINT)
_OPENDATALAB_MINERU_IMPORT_ERROR = None if _OPENDATALAB_MINERU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MinerU adapter"
)


_logger = logging.getLogger("oktimas.opendatalab_mineru")


def is_opendatalab_mineru_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENDATALAB_MINERU_AVAILABLE


def opendatalab_mineru_memory_add(text: str, namespace: str = "opendatalab_mineru") -> str:
    """Store a note in the OKTIMAS memory layer under the MinerU namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opendatalab_mineru_memory_search(query: str, namespace: str = "opendatalab_mineru", k: int = 3) -> list:
    """Search OKTIMAS memory for MinerU notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opendatalab_mineru_get_info() -> dict:
    """Return MinerU integration info for discovery/registry."""
    return {
        "name": "MinerU",
        "repo": "https://github.com/opendatalab/mineru",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _OPENDATALAB_MINERU_AVAILABLE,
        "load_error": _OPENDATALAB_MINERU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opendatalab_mineru_available",
            "opendatalab_mineru_memory_add",
            "opendatalab_mineru_memory_search",
        ],
    }


__all__ = [
    "is_opendatalab_mineru_available",
    "opendatalab_mineru_memory_add",
    "opendatalab_mineru_memory_search",
    "opendatalab_mineru_get_info",
]

if _OPENDATALAB_MINERU_AVAILABLE:
    _logger.info("MinerU adapter configured")
else:
    _logger.debug("MinerU adapter not configured")
