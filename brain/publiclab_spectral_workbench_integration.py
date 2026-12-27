"""publiclab/spectral-workbench integration for OKTIMAS.

publiclab/spectral-workbench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/publiclab/spectral-workbench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PUBLICLAB_SPECTRAL_WORKBENCH_URL',)
_PUBLICLAB_SPECTRAL_WORKBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PUBLICLAB_SPECTRAL_WORKBENCH_ENDPOINT = _val
        break
_PUBLICLAB_SPECTRAL_WORKBENCH_AVAILABLE = bool(_PUBLICLAB_SPECTRAL_WORKBENCH_ENDPOINT)
_PUBLICLAB_SPECTRAL_WORKBENCH_IMPORT_ERROR = None if _PUBLICLAB_SPECTRAL_WORKBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the publiclab/spectral-workbench adapter"
)


_logger = logging.getLogger("oktimas.publiclab_spectral_workbench")


def is_publiclab_spectral_workbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PUBLICLAB_SPECTRAL_WORKBENCH_AVAILABLE


def publiclab_spectral_workbench_memory_add(text: str, namespace: str = "publiclab_spectral_workbench") -> str:
    """Store a note in the OKTIMAS memory layer under the publiclab/spectral-workbench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def publiclab_spectral_workbench_memory_search(query: str, namespace: str = "publiclab_spectral_workbench", k: int = 3) -> list:
    """Search OKTIMAS memory for publiclab/spectral-workbench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def publiclab_spectral_workbench_get_info() -> dict:
    """Return publiclab/spectral-workbench integration info for discovery/registry."""
    return {
        "name": "publiclab/spectral-workbench",
        "repo": "https://github.com/publiclab/spectral-workbench",
        "license": "unverified",
        "kind": "adapter",
        "available": _PUBLICLAB_SPECTRAL_WORKBENCH_AVAILABLE,
        "load_error": _PUBLICLAB_SPECTRAL_WORKBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_publiclab_spectral_workbench_available",
            "publiclab_spectral_workbench_memory_add",
            "publiclab_spectral_workbench_memory_search",
        ],
    }


__all__ = [
    "is_publiclab_spectral_workbench_available",
    "publiclab_spectral_workbench_memory_add",
    "publiclab_spectral_workbench_memory_search",
    "publiclab_spectral_workbench_get_info",
]

if _PUBLICLAB_SPECTRAL_WORKBENCH_AVAILABLE:
    _logger.info("publiclab/spectral-workbench adapter configured")
else:
    _logger.debug("publiclab/spectral-workbench adapter not configured")
