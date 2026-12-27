"""EdgeX Go integration for OKTIMAS.

EdgeX Go (unverified) [811] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/edgexfoundry/edgex-go

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EDGEX_GO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EDGEX_GO_ENDPOINT = _val
        break
_EDGEX_GO_AVAILABLE = bool(_EDGEX_GO_ENDPOINT)
_EDGEX_GO_IMPORT_ERROR = None if _EDGEX_GO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EdgeX Go adapter"
)


_logger = logging.getLogger("oktimas.edgex_go")


def is_edgex_go_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EDGEX_GO_AVAILABLE


def edgex_go_memory_add(text: str, namespace: str = "edgex_go") -> str:
    """Store a note in the OKTIMAS memory layer under the EdgeX Go namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def edgex_go_memory_search(query: str, namespace: str = "edgex_go", k: int = 3) -> list:
    """Search OKTIMAS memory for EdgeX Go notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def edgex_go_get_info() -> dict:
    """Return EdgeX Go integration info for discovery/registry."""
    return {
        "name": "EdgeX Go",
        "repo": "https://github.com/edgexfoundry/edgex-go",
        "license": "unverified",
        "kind": "adapter",
        "available": _EDGEX_GO_AVAILABLE,
        "load_error": _EDGEX_GO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_edgex_go_available",
            "edgex_go_memory_add",
            "edgex_go_memory_search",
        ],
    }


__all__ = [
    "is_edgex_go_available",
    "edgex_go_memory_add",
    "edgex_go_memory_search",
    "edgex_go_get_info",
]

if _EDGEX_GO_AVAILABLE:
    _logger.info("EdgeX Go adapter configured")
else:
    _logger.debug("EdgeX Go adapter not configured")
