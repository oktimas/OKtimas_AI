"""PPTAgent integration for OKTIMAS.

PPTAgent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/icip-cas/PPTAgent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PPTAGENT_URL',)
_PPTAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PPTAGENT_ENDPOINT = _val
        break
_PPTAGENT_AVAILABLE = bool(_PPTAGENT_ENDPOINT)
_PPTAGENT_IMPORT_ERROR = None if _PPTAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PPTAgent adapter"
)


_logger = logging.getLogger("oktimas.pptagent")


def is_pptagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PPTAGENT_AVAILABLE


def pptagent_memory_add(text: str, namespace: str = "pptagent") -> str:
    """Store a note in the OKTIMAS memory layer under the PPTAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pptagent_memory_search(query: str, namespace: str = "pptagent", k: int = 3) -> list:
    """Search OKTIMAS memory for PPTAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pptagent_get_info() -> dict:
    """Return PPTAgent integration info for discovery/registry."""
    return {
        "name": "PPTAgent",
        "repo": "https://github.com/icip-cas/PPTAgent",
        "license": "unverified",
        "kind": "adapter",
        "available": _PPTAGENT_AVAILABLE,
        "load_error": _PPTAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pptagent_available",
            "pptagent_memory_add",
            "pptagent_memory_search",
        ],
    }


__all__ = [
    "is_pptagent_available",
    "pptagent_memory_add",
    "pptagent_memory_search",
    "pptagent_get_info",
]

if _PPTAGENT_AVAILABLE:
    _logger.info("PPTAgent adapter configured")
else:
    _logger.debug("PPTAgent adapter not configured")
