"""Neovim integration for OKTIMAS.

Neovim (Apache) [477] — optional Python package bridge with OKTIMAS memory.
https://github.com/neovim/neovim

License: Apache. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NEOVIM_AVAILABLE = False
_NEOVIM_IMPORT_ERROR = None
try:
    import neovim  # type: ignore
    _NEOVIM_AVAILABLE = True
    _NEOVIM_IMPORT_ERROR = None
except BaseException as exc:
    _NEOVIM_AVAILABLE = False
    _NEOVIM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.neovim")
_ENV_REQUIRED = ()


def is_neovim_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NEOVIM_AVAILABLE


def neovim_memory_add(text: str, namespace: str = "neovim") -> str:
    """Store a note in the OKTIMAS memory layer under the Neovim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neovim_memory_search(query: str, namespace: str = "neovim", k: int = 3) -> list:
    """Search OKTIMAS memory for Neovim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neovim_get_info() -> dict:
    """Return Neovim integration info for discovery/registry."""
    info = {
        "name": "Neovim",
        "repo": "https://github.com/neovim/neovim",
        "license": "Apache",
        "package": "neovim",
        "available": _NEOVIM_AVAILABLE,
        "load_error": _NEOVIM_IMPORT_ERROR,
        "capabilities": [
            "is_neovim_available",
            "neovim_memory_add",
            "neovim_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_neovim_available",
    "neovim_memory_add",
    "neovim_memory_search",
    "neovim_get_info",
]

if _NEOVIM_AVAILABLE:
    _logger.info("Neovim integration loaded")
else:
    _logger.debug("Neovim not available - no-op bridge")
