"""indra integration for OKTIMAS.

indra (Apache-2.0) [127] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datalab-to/indra

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INDRA_URL',)
_INDRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INDRA_ENDPOINT = _val
        break
_INDRA_AVAILABLE = bool(_INDRA_ENDPOINT)
_INDRA_IMPORT_ERROR = None if _INDRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the indra adapter"
)


_logger = logging.getLogger("oktimas.indra")


def is_indra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INDRA_AVAILABLE


def indra_memory_add(text: str, namespace: str = "indra") -> str:
    """Store a note in the OKTIMAS memory layer under the indra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def indra_memory_search(query: str, namespace: str = "indra", k: int = 3) -> list:
    """Search OKTIMAS memory for indra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def indra_get_info() -> dict:
    """Return indra integration info for discovery/registry."""
    return {
        "name": "indra",
        "repo": "https://github.com/datalab-to/indra",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _INDRA_AVAILABLE,
        "load_error": _INDRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_indra_available",
            "indra_memory_add",
            "indra_memory_search",
        ],
    }


__all__ = [
    "is_indra_available",
    "indra_memory_add",
    "indra_memory_search",
    "indra_get_info",
]

if _INDRA_AVAILABLE:
    _logger.info("indra adapter configured")
else:
    _logger.debug("indra adapter not configured")
