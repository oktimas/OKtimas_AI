"""aci integration for OKTIMAS.

aci (Apache-2.0) [81] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aipotheosis-labs/aci

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACI_URL',)
_ACI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACI_ENDPOINT = _val
        break
_ACI_AVAILABLE = bool(_ACI_ENDPOINT)
_ACI_IMPORT_ERROR = None if _ACI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the aci adapter"
)


_logger = logging.getLogger("oktimas.aci")


def is_aci_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACI_AVAILABLE


def aci_memory_add(text: str, namespace: str = "aci") -> str:
    """Store a note in the OKTIMAS memory layer under the aci namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aci_memory_search(query: str, namespace: str = "aci", k: int = 3) -> list:
    """Search OKTIMAS memory for aci notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aci_get_info() -> dict:
    """Return aci integration info for discovery/registry."""
    return {
        "name": "aci",
        "repo": "https://github.com/aipotheosis-labs/aci",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ACI_AVAILABLE,
        "load_error": _ACI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aci_available",
            "aci_memory_add",
            "aci_memory_search",
        ],
    }


__all__ = [
    "is_aci_available",
    "aci_memory_add",
    "aci_memory_search",
    "aci_get_info",
]

if _ACI_AVAILABLE:
    _logger.info("aci adapter configured")
else:
    _logger.debug("aci adapter not configured")
