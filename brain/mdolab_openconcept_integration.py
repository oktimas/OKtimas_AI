"""mdolab/openconcept integration for OKTIMAS.

mdolab/openconcept (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mdolab/openconcept

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MDOLAB_OPENCONCEPT_URL',)
_MDOLAB_OPENCONCEPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MDOLAB_OPENCONCEPT_ENDPOINT = _val
        break
_MDOLAB_OPENCONCEPT_AVAILABLE = bool(_MDOLAB_OPENCONCEPT_ENDPOINT)
_MDOLAB_OPENCONCEPT_IMPORT_ERROR = None if _MDOLAB_OPENCONCEPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mdolab/openconcept adapter"
)


_logger = logging.getLogger("oktimas.mdolab_openconcept")


def is_mdolab_openconcept_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MDOLAB_OPENCONCEPT_AVAILABLE


def mdolab_openconcept_memory_add(text: str, namespace: str = "mdolab_openconcept") -> str:
    """Store a note in the OKTIMAS memory layer under the mdolab/openconcept namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mdolab_openconcept_memory_search(query: str, namespace: str = "mdolab_openconcept", k: int = 3) -> list:
    """Search OKTIMAS memory for mdolab/openconcept notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mdolab_openconcept_get_info() -> dict:
    """Return mdolab/openconcept integration info for discovery/registry."""
    return {
        "name": "mdolab/openconcept",
        "repo": "https://github.com/mdolab/openconcept",
        "license": "unverified",
        "kind": "adapter",
        "available": _MDOLAB_OPENCONCEPT_AVAILABLE,
        "load_error": _MDOLAB_OPENCONCEPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mdolab_openconcept_available",
            "mdolab_openconcept_memory_add",
            "mdolab_openconcept_memory_search",
        ],
    }


__all__ = [
    "is_mdolab_openconcept_available",
    "mdolab_openconcept_memory_add",
    "mdolab_openconcept_memory_search",
    "mdolab_openconcept_get_info",
]

if _MDOLAB_OPENCONCEPT_AVAILABLE:
    _logger.info("mdolab/openconcept adapter configured")
else:
    _logger.debug("mdolab/openconcept adapter not configured")
