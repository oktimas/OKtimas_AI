"""mdolab/adflow integration for OKTIMAS.

mdolab/adflow (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mdolab/adflow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MDOLAB_ADFLOW_URL',)
_MDOLAB_ADFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MDOLAB_ADFLOW_ENDPOINT = _val
        break
_MDOLAB_ADFLOW_AVAILABLE = bool(_MDOLAB_ADFLOW_ENDPOINT)
_MDOLAB_ADFLOW_IMPORT_ERROR = None if _MDOLAB_ADFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mdolab/adflow adapter"
)


_logger = logging.getLogger("oktimas.mdolab_adflow")


def is_mdolab_adflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MDOLAB_ADFLOW_AVAILABLE


def mdolab_adflow_memory_add(text: str, namespace: str = "mdolab_adflow") -> str:
    """Store a note in the OKTIMAS memory layer under the mdolab/adflow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mdolab_adflow_memory_search(query: str, namespace: str = "mdolab_adflow", k: int = 3) -> list:
    """Search OKTIMAS memory for mdolab/adflow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mdolab_adflow_get_info() -> dict:
    """Return mdolab/adflow integration info for discovery/registry."""
    return {
        "name": "mdolab/adflow",
        "repo": "https://github.com/mdolab/adflow",
        "license": "unverified",
        "kind": "adapter",
        "available": _MDOLAB_ADFLOW_AVAILABLE,
        "load_error": _MDOLAB_ADFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mdolab_adflow_available",
            "mdolab_adflow_memory_add",
            "mdolab_adflow_memory_search",
        ],
    }


__all__ = [
    "is_mdolab_adflow_available",
    "mdolab_adflow_memory_add",
    "mdolab_adflow_memory_search",
    "mdolab_adflow_get_info",
]

if _MDOLAB_ADFLOW_AVAILABLE:
    _logger.info("mdolab/adflow adapter configured")
else:
    _logger.debug("mdolab/adflow adapter not configured")
