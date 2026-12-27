"""jarvis integration for OKTIMAS.

jarvis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ethanplusai/jarvis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETHANPLUSAI_JARVIS_URL',)
_ETHANPLUSAI_JARVIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETHANPLUSAI_JARVIS_ENDPOINT = _val
        break
_ETHANPLUSAI_JARVIS_AVAILABLE = bool(_ETHANPLUSAI_JARVIS_ENDPOINT)
_ETHANPLUSAI_JARVIS_IMPORT_ERROR = None if _ETHANPLUSAI_JARVIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jarvis adapter"
)


_logger = logging.getLogger("oktimas.ethanplusai_jarvis")


def is_ethanplusai_jarvis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETHANPLUSAI_JARVIS_AVAILABLE


def ethanplusai_jarvis_memory_add(text: str, namespace: str = "ethanplusai_jarvis") -> str:
    """Store a note in the OKTIMAS memory layer under the jarvis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ethanplusai_jarvis_memory_search(query: str, namespace: str = "ethanplusai_jarvis", k: int = 3) -> list:
    """Search OKTIMAS memory for jarvis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ethanplusai_jarvis_get_info() -> dict:
    """Return jarvis integration info for discovery/registry."""
    return {
        "name": "jarvis",
        "repo": "https://github.com/ethanplusai/jarvis",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETHANPLUSAI_JARVIS_AVAILABLE,
        "load_error": _ETHANPLUSAI_JARVIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ethanplusai_jarvis_available",
            "ethanplusai_jarvis_memory_add",
            "ethanplusai_jarvis_memory_search",
        ],
    }


__all__ = [
    "is_ethanplusai_jarvis_available",
    "ethanplusai_jarvis_memory_add",
    "ethanplusai_jarvis_memory_search",
    "ethanplusai_jarvis_get_info",
]

if _ETHANPLUSAI_JARVIS_AVAILABLE:
    _logger.info("jarvis adapter configured")
else:
    _logger.debug("jarvis adapter not configured")
