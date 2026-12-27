"""OmniH2O integration for OKTIMAS.

OmniH2O (unverified) [542] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LeCAR-Lab/human2humanoid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OMNIH2O_URL',)
_OMNIH2O_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMNIH2O_ENDPOINT = _val
        break
_OMNIH2O_AVAILABLE = bool(_OMNIH2O_ENDPOINT)
_OMNIH2O_IMPORT_ERROR = None if _OMNIH2O_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OmniH2O adapter"
)


_logger = logging.getLogger("oktimas.omnih2o")


def is_omnih2o_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMNIH2O_AVAILABLE


def omnih2o_memory_add(text: str, namespace: str = "omnih2o") -> str:
    """Store a note in the OKTIMAS memory layer under the OmniH2O namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omnih2o_memory_search(query: str, namespace: str = "omnih2o", k: int = 3) -> list:
    """Search OKTIMAS memory for OmniH2O notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omnih2o_get_info() -> dict:
    """Return OmniH2O integration info for discovery/registry."""
    return {
        "name": "OmniH2O",
        "repo": "https://github.com/LeCAR-Lab/human2humanoid",
        "license": "unverified",
        "kind": "adapter",
        "available": _OMNIH2O_AVAILABLE,
        "load_error": _OMNIH2O_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omnih2o_available",
            "omnih2o_memory_add",
            "omnih2o_memory_search",
        ],
    }


__all__ = [
    "is_omnih2o_available",
    "omnih2o_memory_add",
    "omnih2o_memory_search",
    "omnih2o_get_info",
]

if _OMNIH2O_AVAILABLE:
    _logger.info("OmniH2O adapter configured")
else:
    _logger.debug("OmniH2O adapter not configured")
