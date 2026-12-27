"""BurntSushi/ripgrep integration for OKTIMAS.

BurntSushi/ripgrep (unverified) [1125] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BurntSushi/ripgrep

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RIPGREP_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIPGREP_2_ENDPOINT = _val
        break
_RIPGREP_2_AVAILABLE = bool(_RIPGREP_2_ENDPOINT)
_RIPGREP_2_IMPORT_ERROR = None if _RIPGREP_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BurntSushi/ripgrep adapter"
)


_logger = logging.getLogger("oktimas.ripgrep_2")


def is_ripgrep_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIPGREP_2_AVAILABLE


def ripgrep_2_memory_add(text: str, namespace: str = "ripgrep_2") -> str:
    """Store a note in the OKTIMAS memory layer under the BurntSushi/ripgrep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ripgrep_2_memory_search(query: str, namespace: str = "ripgrep_2", k: int = 3) -> list:
    """Search OKTIMAS memory for BurntSushi/ripgrep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ripgrep_2_get_info() -> dict:
    """Return BurntSushi/ripgrep integration info for discovery/registry."""
    return {
        "name": "BurntSushi/ripgrep",
        "repo": "https://github.com/BurntSushi/ripgrep",
        "license": "unverified",
        "kind": "adapter",
        "available": _RIPGREP_2_AVAILABLE,
        "load_error": _RIPGREP_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ripgrep_2_available",
            "ripgrep_2_memory_add",
            "ripgrep_2_memory_search",
        ],
    }


__all__ = [
    "is_ripgrep_2_available",
    "ripgrep_2_memory_add",
    "ripgrep_2_memory_search",
    "ripgrep_2_get_info",
]

if _RIPGREP_2_AVAILABLE:
    _logger.info("BurntSushi/ripgrep adapter configured")
else:
    _logger.debug("BurntSushi/ripgrep adapter not configured")
