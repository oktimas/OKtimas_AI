"""falco integration for OKTIMAS.

falco (unverified) [1479] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/falcosecurity/falco

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FALCO_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FALCO_2_ENDPOINT = _val
        break
_FALCO_2_AVAILABLE = bool(_FALCO_2_ENDPOINT)
_FALCO_2_IMPORT_ERROR = None if _FALCO_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the falco adapter"
)


_logger = logging.getLogger("oktimas.falco_2")


def is_falco_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FALCO_2_AVAILABLE


def falco_2_memory_add(text: str, namespace: str = "falco_2") -> str:
    """Store a note in the OKTIMAS memory layer under the falco namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def falco_2_memory_search(query: str, namespace: str = "falco_2", k: int = 3) -> list:
    """Search OKTIMAS memory for falco notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def falco_2_get_info() -> dict:
    """Return falco integration info for discovery/registry."""
    return {
        "name": "falco",
        "repo": "https://github.com/falcosecurity/falco",
        "license": "unverified",
        "kind": "adapter",
        "available": _FALCO_2_AVAILABLE,
        "load_error": _FALCO_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_falco_2_available",
            "falco_2_memory_add",
            "falco_2_memory_search",
        ],
    }


__all__ = [
    "is_falco_2_available",
    "falco_2_memory_add",
    "falco_2_memory_search",
    "falco_2_get_info",
]

if _FALCO_2_AVAILABLE:
    _logger.info("falco adapter configured")
else:
    _logger.debug("falco adapter not configured")
