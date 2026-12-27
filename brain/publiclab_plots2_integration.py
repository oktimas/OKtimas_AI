"""publiclab/plots2 integration for OKTIMAS.

publiclab/plots2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/publiclab/plots2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PUBLICLAB_PLOTS2_URL',)
_PUBLICLAB_PLOTS2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PUBLICLAB_PLOTS2_ENDPOINT = _val
        break
_PUBLICLAB_PLOTS2_AVAILABLE = bool(_PUBLICLAB_PLOTS2_ENDPOINT)
_PUBLICLAB_PLOTS2_IMPORT_ERROR = None if _PUBLICLAB_PLOTS2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the publiclab/plots2 adapter"
)


_logger = logging.getLogger("oktimas.publiclab_plots2")


def is_publiclab_plots2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PUBLICLAB_PLOTS2_AVAILABLE


def publiclab_plots2_memory_add(text: str, namespace: str = "publiclab_plots2") -> str:
    """Store a note in the OKTIMAS memory layer under the publiclab/plots2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def publiclab_plots2_memory_search(query: str, namespace: str = "publiclab_plots2", k: int = 3) -> list:
    """Search OKTIMAS memory for publiclab/plots2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def publiclab_plots2_get_info() -> dict:
    """Return publiclab/plots2 integration info for discovery/registry."""
    return {
        "name": "publiclab/plots2",
        "repo": "https://github.com/publiclab/plots2",
        "license": "unverified",
        "kind": "adapter",
        "available": _PUBLICLAB_PLOTS2_AVAILABLE,
        "load_error": _PUBLICLAB_PLOTS2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_publiclab_plots2_available",
            "publiclab_plots2_memory_add",
            "publiclab_plots2_memory_search",
        ],
    }


__all__ = [
    "is_publiclab_plots2_available",
    "publiclab_plots2_memory_add",
    "publiclab_plots2_memory_search",
    "publiclab_plots2_get_info",
]

if _PUBLICLAB_PLOTS2_AVAILABLE:
    _logger.info("publiclab/plots2 adapter configured")
else:
    _logger.debug("publiclab/plots2 adapter not configured")
