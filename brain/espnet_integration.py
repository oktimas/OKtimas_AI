"""ESPnet integration for OKTIMAS.

ESPnet (Apache Software License) [717] — optional Python package bridge with OKTIMAS memory.
https://github.com/espnet/espnet

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ESPNET_AVAILABLE = False
_ESPNET_IMPORT_ERROR = None
try:
    import espnet  # type: ignore
    _ESPNET_AVAILABLE = True
    _ESPNET_IMPORT_ERROR = None
except BaseException as exc:
    _ESPNET_AVAILABLE = False
    _ESPNET_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.espnet")
_ENV_REQUIRED = ()


def is_espnet_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ESPNET_AVAILABLE


def espnet_memory_add(text: str, namespace: str = "espnet") -> str:
    """Store a note in the OKTIMAS memory layer under the ESPnet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def espnet_memory_search(query: str, namespace: str = "espnet", k: int = 3) -> list:
    """Search OKTIMAS memory for ESPnet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def espnet_get_info() -> dict:
    """Return ESPnet integration info for discovery/registry."""
    info = {
        "name": "ESPnet",
        "repo": "https://github.com/espnet/espnet",
        "license": "Apache Software License",
        "package": "espnet",
        "available": _ESPNET_AVAILABLE,
        "load_error": _ESPNET_IMPORT_ERROR,
        "capabilities": [
            "is_espnet_available",
            "espnet_memory_add",
            "espnet_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_espnet_available",
    "espnet_memory_add",
    "espnet_memory_search",
    "espnet_get_info",
]

if _ESPNET_AVAILABLE:
    _logger.info("ESPnet integration loaded")
else:
    _logger.debug("ESPnet not available - no-op bridge")
