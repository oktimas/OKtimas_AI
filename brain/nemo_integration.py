"""NeMo integration for OKTIMAS.

NeMo (Apache Software License) [715] — optional Python package bridge with OKTIMAS memory.
https://github.com/NVIDIA-NeMo/Speech

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NEMO_AVAILABLE = False
_NEMO_IMPORT_ERROR = None
try:
    import nemo  # type: ignore
    _NEMO_AVAILABLE = True
    _NEMO_IMPORT_ERROR = None
except BaseException as exc:
    _NEMO_AVAILABLE = False
    _NEMO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nemo")
_ENV_REQUIRED = ()


def is_nemo_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NEMO_AVAILABLE


def nemo_memory_add(text: str, namespace: str = "nemo") -> str:
    """Store a note in the OKTIMAS memory layer under the NeMo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nemo_memory_search(query: str, namespace: str = "nemo", k: int = 3) -> list:
    """Search OKTIMAS memory for NeMo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nemo_get_info() -> dict:
    """Return NeMo integration info for discovery/registry."""
    info = {
        "name": "NeMo",
        "repo": "https://github.com/NVIDIA-NeMo/Speech",
        "license": "Apache Software License",
        "package": "nemo_toolkit",
        "available": _NEMO_AVAILABLE,
        "load_error": _NEMO_IMPORT_ERROR,
        "capabilities": [
            "is_nemo_available",
            "nemo_memory_add",
            "nemo_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nemo_available",
    "nemo_memory_add",
    "nemo_memory_search",
    "nemo_get_info",
]

if _NEMO_AVAILABLE:
    _logger.info("NeMo integration loaded")
else:
    _logger.debug("NeMo not available - no-op bridge")
