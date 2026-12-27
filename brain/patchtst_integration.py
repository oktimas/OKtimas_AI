"""PatchTST integration for OKTIMAS.

PatchTST (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yuqinie98/patchtst

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PATCHTST_URL',)
_PATCHTST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PATCHTST_ENDPOINT = _val
        break
_PATCHTST_AVAILABLE = bool(_PATCHTST_ENDPOINT)
_PATCHTST_IMPORT_ERROR = None if _PATCHTST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PatchTST adapter"
)


_logger = logging.getLogger("oktimas.patchtst")


def is_patchtst_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PATCHTST_AVAILABLE


def patchtst_memory_add(text: str, namespace: str = "patchtst") -> str:
    """Store a note in the OKTIMAS memory layer under the PatchTST namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def patchtst_memory_search(query: str, namespace: str = "patchtst", k: int = 3) -> list:
    """Search OKTIMAS memory for PatchTST notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def patchtst_get_info() -> dict:
    """Return PatchTST integration info for discovery/registry."""
    return {
        "name": "PatchTST",
        "repo": "https://github.com/yuqinie98/patchtst",
        "license": "unverified",
        "kind": "adapter",
        "available": _PATCHTST_AVAILABLE,
        "load_error": _PATCHTST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_patchtst_available",
            "patchtst_memory_add",
            "patchtst_memory_search",
        ],
    }


__all__ = [
    "is_patchtst_available",
    "patchtst_memory_add",
    "patchtst_memory_search",
    "patchtst_get_info",
]

if _PATCHTST_AVAILABLE:
    _logger.info("PatchTST adapter configured")
else:
    _logger.debug("PatchTST adapter not configured")
