"""SpruceID SSI integration for OKTIMAS.

SpruceID SSI (unverified) [254] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spruceid/ssi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPRUCEID_SSI_URL',)
_SPRUCEID_SSI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPRUCEID_SSI_ENDPOINT = _val
        break
_SPRUCEID_SSI_AVAILABLE = bool(_SPRUCEID_SSI_ENDPOINT)
_SPRUCEID_SSI_IMPORT_ERROR = None if _SPRUCEID_SSI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SpruceID SSI adapter"
)


_logger = logging.getLogger("oktimas.spruceid_ssi")


def is_spruceid_ssi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPRUCEID_SSI_AVAILABLE


def spruceid_ssi_memory_add(text: str, namespace: str = "spruceid_ssi") -> str:
    """Store a note in the OKTIMAS memory layer under the SpruceID SSI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spruceid_ssi_memory_search(query: str, namespace: str = "spruceid_ssi", k: int = 3) -> list:
    """Search OKTIMAS memory for SpruceID SSI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spruceid_ssi_get_info() -> dict:
    """Return SpruceID SSI integration info for discovery/registry."""
    return {
        "name": "SpruceID SSI",
        "repo": "https://github.com/spruceid/ssi",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPRUCEID_SSI_AVAILABLE,
        "load_error": _SPRUCEID_SSI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spruceid_ssi_available",
            "spruceid_ssi_memory_add",
            "spruceid_ssi_memory_search",
        ],
    }


__all__ = [
    "is_spruceid_ssi_available",
    "spruceid_ssi_memory_add",
    "spruceid_ssi_memory_search",
    "spruceid_ssi_get_info",
]

if _SPRUCEID_SSI_AVAILABLE:
    _logger.info("SpruceID SSI adapter configured")
else:
    _logger.debug("SpruceID SSI adapter not configured")
