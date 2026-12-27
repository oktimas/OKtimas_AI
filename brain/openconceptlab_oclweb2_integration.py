"""OpenConceptLab/oclweb2 integration for OKTIMAS.

OpenConceptLab/oclweb2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenConceptLab/oclweb2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCONCEPTLAB_OCLWEB2_URL',)
_OPENCONCEPTLAB_OCLWEB2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCONCEPTLAB_OCLWEB2_ENDPOINT = _val
        break
_OPENCONCEPTLAB_OCLWEB2_AVAILABLE = bool(_OPENCONCEPTLAB_OCLWEB2_ENDPOINT)
_OPENCONCEPTLAB_OCLWEB2_IMPORT_ERROR = None if _OPENCONCEPTLAB_OCLWEB2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenConceptLab/oclweb2 adapter"
)


_logger = logging.getLogger("oktimas.openconceptlab_oclweb2")


def is_openconceptlab_oclweb2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCONCEPTLAB_OCLWEB2_AVAILABLE


def openconceptlab_oclweb2_memory_add(text: str, namespace: str = "openconceptlab_oclweb2") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenConceptLab/oclweb2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openconceptlab_oclweb2_memory_search(query: str, namespace: str = "openconceptlab_oclweb2", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenConceptLab/oclweb2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openconceptlab_oclweb2_get_info() -> dict:
    """Return OpenConceptLab/oclweb2 integration info for discovery/registry."""
    return {
        "name": "OpenConceptLab/oclweb2",
        "repo": "https://github.com/OpenConceptLab/oclweb2",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCONCEPTLAB_OCLWEB2_AVAILABLE,
        "load_error": _OPENCONCEPTLAB_OCLWEB2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openconceptlab_oclweb2_available",
            "openconceptlab_oclweb2_memory_add",
            "openconceptlab_oclweb2_memory_search",
        ],
    }


__all__ = [
    "is_openconceptlab_oclweb2_available",
    "openconceptlab_oclweb2_memory_add",
    "openconceptlab_oclweb2_memory_search",
    "openconceptlab_oclweb2_get_info",
]

if _OPENCONCEPTLAB_OCLWEB2_AVAILABLE:
    _logger.info("OpenConceptLab/oclweb2 adapter configured")
else:
    _logger.debug("OpenConceptLab/oclweb2 adapter not configured")
