"""ekko-studio integration for OKTIMAS.

ekko-studio (NOASSERTION) [16] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EKKOLearnAI/ekko-studio

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EKKO_STUDIO_I_URL',)
_EKKO_STUDIO_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EKKO_STUDIO_I_ENDPOINT = _val
        break
_EKKO_STUDIO_I_AVAILABLE = bool(_EKKO_STUDIO_I_ENDPOINT)
_EKKO_STUDIO_I_IMPORT_ERROR = None if _EKKO_STUDIO_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ekko-studio adapter"
)


_logger = logging.getLogger("oktimas.ekko_studio_i")


def is_ekko_studio_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EKKO_STUDIO_I_AVAILABLE


def ekko_studio_i_memory_add(text: str, namespace: str = "ekko_studio_i") -> str:
    """Store a note in the OKTIMAS memory layer under the ekko-studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ekko_studio_i_memory_search(query: str, namespace: str = "ekko_studio_i", k: int = 3) -> list:
    """Search OKTIMAS memory for ekko-studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ekko_studio_i_get_info() -> dict:
    """Return ekko-studio integration info for discovery/registry."""
    return {
        "name": "ekko-studio",
        "repo": "https://github.com/EKKOLearnAI/ekko-studio",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _EKKO_STUDIO_I_AVAILABLE,
        "load_error": _EKKO_STUDIO_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ekko_studio_i_available",
            "ekko_studio_i_memory_add",
            "ekko_studio_i_memory_search",
        ],
    }


__all__ = [
    "is_ekko_studio_i_available",
    "ekko_studio_i_memory_add",
    "ekko_studio_i_memory_search",
    "ekko_studio_i_get_info",
]

if _EKKO_STUDIO_I_AVAILABLE:
    _logger.info("ekko-studio adapter configured")
else:
    _logger.debug("ekko-studio adapter not configured")
