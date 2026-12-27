"""simulot/immich-go integration for OKTIMAS.

simulot/immich-go (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simulot/immich-go

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIMULOT_IMMICH_GO_URL',)
_SIMULOT_IMMICH_GO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIMULOT_IMMICH_GO_ENDPOINT = _val
        break
_SIMULOT_IMMICH_GO_AVAILABLE = bool(_SIMULOT_IMMICH_GO_ENDPOINT)
_SIMULOT_IMMICH_GO_IMPORT_ERROR = None if _SIMULOT_IMMICH_GO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the simulot/immich-go adapter"
)


_logger = logging.getLogger("oktimas.simulot_immich_go")


def is_simulot_immich_go_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIMULOT_IMMICH_GO_AVAILABLE


def simulot_immich_go_memory_add(text: str, namespace: str = "simulot_immich_go") -> str:
    """Store a note in the OKTIMAS memory layer under the simulot/immich-go namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simulot_immich_go_memory_search(query: str, namespace: str = "simulot_immich_go", k: int = 3) -> list:
    """Search OKTIMAS memory for simulot/immich-go notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simulot_immich_go_get_info() -> dict:
    """Return simulot/immich-go integration info for discovery/registry."""
    return {
        "name": "simulot/immich-go",
        "repo": "https://github.com/simulot/immich-go",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIMULOT_IMMICH_GO_AVAILABLE,
        "load_error": _SIMULOT_IMMICH_GO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_simulot_immich_go_available",
            "simulot_immich_go_memory_add",
            "simulot_immich_go_memory_search",
        ],
    }


__all__ = [
    "is_simulot_immich_go_available",
    "simulot_immich_go_memory_add",
    "simulot_immich_go_memory_search",
    "simulot_immich_go_get_info",
]

if _SIMULOT_IMMICH_GO_AVAILABLE:
    _logger.info("simulot/immich-go adapter configured")
else:
    _logger.debug("simulot/immich-go adapter not configured")
