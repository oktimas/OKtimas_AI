"""nnU-Net integration for OKTIMAS.

nnU-Net (Apache License Version 2.0, January 2004) [935] — optional Python package bridge with OKTIMAS memory.
https://github.com/MIC-DKFZ/nnUNet

License: Apache License Version 2.0, January 2004. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NNUNET_AVAILABLE = False
_NNUNET_IMPORT_ERROR = None
try:
    import nnunetv2  # type: ignore
    _NNUNET_AVAILABLE = True
    _NNUNET_IMPORT_ERROR = None
except BaseException as exc:
    _NNUNET_AVAILABLE = False
    _NNUNET_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nnunet")
_ENV_REQUIRED = ()


def is_nnunet_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NNUNET_AVAILABLE


def nnunet_memory_add(text: str, namespace: str = "nnunet") -> str:
    """Store a note in the OKTIMAS memory layer under the nnU-Net namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nnunet_memory_search(query: str, namespace: str = "nnunet", k: int = 3) -> list:
    """Search OKTIMAS memory for nnU-Net notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nnunet_get_info() -> dict:
    """Return nnU-Net integration info for discovery/registry."""
    info = {
        "name": "nnU-Net",
        "repo": "https://github.com/MIC-DKFZ/nnUNet",
        "license": "Apache License Version 2.0, January 2004",
        "package": "nnunetv2",
        "available": _NNUNET_AVAILABLE,
        "load_error": _NNUNET_IMPORT_ERROR,
        "capabilities": [
            "is_nnunet_available",
            "nnunet_memory_add",
            "nnunet_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nnunet_available",
    "nnunet_memory_add",
    "nnunet_memory_search",
    "nnunet_get_info",
]

if _NNUNET_AVAILABLE:
    _logger.info("nnU-Net integration loaded")
else:
    _logger.debug("nnU-Net not available - no-op bridge")
