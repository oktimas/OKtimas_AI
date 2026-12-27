"""ekko-studio integration for OKTIMAS.

ekko-studio (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ekkolearnai/ekko-studio

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EKKOLEARNAI_EKKO_STUDIO_URL',)
_EKKOLEARNAI_EKKO_STUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EKKOLEARNAI_EKKO_STUDIO_ENDPOINT = _val
        break
_EKKOLEARNAI_EKKO_STUDIO_AVAILABLE = bool(_EKKOLEARNAI_EKKO_STUDIO_ENDPOINT)
_EKKOLEARNAI_EKKO_STUDIO_IMPORT_ERROR = None if _EKKOLEARNAI_EKKO_STUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ekko-studio adapter"
)


_logger = logging.getLogger("oktimas.ekkolearnai_ekko_studio")


def is_ekkolearnai_ekko_studio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EKKOLEARNAI_EKKO_STUDIO_AVAILABLE


def ekkolearnai_ekko_studio_memory_add(text: str, namespace: str = "ekkolearnai_ekko_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the ekko-studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ekkolearnai_ekko_studio_memory_search(query: str, namespace: str = "ekkolearnai_ekko_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for ekko-studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ekkolearnai_ekko_studio_get_info() -> dict:
    """Return ekko-studio integration info for discovery/registry."""
    return {
        "name": "ekko-studio",
        "repo": "https://github.com/ekkolearnai/ekko-studio",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _EKKOLEARNAI_EKKO_STUDIO_AVAILABLE,
        "load_error": _EKKOLEARNAI_EKKO_STUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ekkolearnai_ekko_studio_available",
            "ekkolearnai_ekko_studio_memory_add",
            "ekkolearnai_ekko_studio_memory_search",
        ],
    }


__all__ = [
    "is_ekkolearnai_ekko_studio_available",
    "ekkolearnai_ekko_studio_memory_add",
    "ekkolearnai_ekko_studio_memory_search",
    "ekkolearnai_ekko_studio_get_info",
]

if _EKKOLEARNAI_EKKO_STUDIO_AVAILABLE:
    _logger.info("ekko-studio adapter configured")
else:
    _logger.debug("ekko-studio adapter not configured")
