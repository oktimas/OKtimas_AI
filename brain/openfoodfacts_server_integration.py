"""openfoodfacts-server integration for OKTIMAS.

openfoodfacts-server (unverified) [1347] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openfoodfacts/openfoodfacts-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENFOODFACTS_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENFOODFACTS_SERVER_ENDPOINT = _val
        break
_OPENFOODFACTS_SERVER_AVAILABLE = bool(_OPENFOODFACTS_SERVER_ENDPOINT)
_OPENFOODFACTS_SERVER_IMPORT_ERROR = None if _OPENFOODFACTS_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openfoodfacts-server adapter"
)


_logger = logging.getLogger("oktimas.openfoodfacts_server")


def is_openfoodfacts_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENFOODFACTS_SERVER_AVAILABLE


def openfoodfacts_server_memory_add(text: str, namespace: str = "openfoodfacts_server") -> str:
    """Store a note in the OKTIMAS memory layer under the openfoodfacts-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfoodfacts_server_memory_search(query: str, namespace: str = "openfoodfacts_server", k: int = 3) -> list:
    """Search OKTIMAS memory for openfoodfacts-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfoodfacts_server_get_info() -> dict:
    """Return openfoodfacts-server integration info for discovery/registry."""
    return {
        "name": "openfoodfacts-server",
        "repo": "https://github.com/openfoodfacts/openfoodfacts-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENFOODFACTS_SERVER_AVAILABLE,
        "load_error": _OPENFOODFACTS_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openfoodfacts_server_available",
            "openfoodfacts_server_memory_add",
            "openfoodfacts_server_memory_search",
        ],
    }


__all__ = [
    "is_openfoodfacts_server_available",
    "openfoodfacts_server_memory_add",
    "openfoodfacts_server_memory_search",
    "openfoodfacts_server_get_info",
]

if _OPENFOODFACTS_SERVER_AVAILABLE:
    _logger.info("openfoodfacts-server adapter configured")
else:
    _logger.debug("openfoodfacts-server adapter not configured")
