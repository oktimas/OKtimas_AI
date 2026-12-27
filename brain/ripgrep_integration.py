"""ripgrep integration for OKTIMAS.

ripgrep (unverified) [472] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BurntSushi/ripgrep

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RIPGREP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIPGREP_ENDPOINT = _val
        break
_RIPGREP_AVAILABLE = bool(_RIPGREP_ENDPOINT)
_RIPGREP_IMPORT_ERROR = None if _RIPGREP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ripgrep adapter"
)


_logger = logging.getLogger("oktimas.ripgrep")


def is_ripgrep_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIPGREP_AVAILABLE


def ripgrep_memory_add(text: str, namespace: str = "ripgrep") -> str:
    """Store a note in the OKTIMAS memory layer under the ripgrep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ripgrep_memory_search(query: str, namespace: str = "ripgrep", k: int = 3) -> list:
    """Search OKTIMAS memory for ripgrep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ripgrep_get_info() -> dict:
    """Return ripgrep integration info for discovery/registry."""
    return {
        "name": "ripgrep",
        "repo": "https://github.com/BurntSushi/ripgrep",
        "license": "unverified",
        "kind": "adapter",
        "available": _RIPGREP_AVAILABLE,
        "load_error": _RIPGREP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ripgrep_available",
            "ripgrep_memory_add",
            "ripgrep_memory_search",
        ],
    }


__all__ = [
    "is_ripgrep_available",
    "ripgrep_memory_add",
    "ripgrep_memory_search",
    "ripgrep_get_info",
]

if _RIPGREP_AVAILABLE:
    _logger.info("ripgrep adapter configured")
else:
    _logger.debug("ripgrep adapter not configured")
