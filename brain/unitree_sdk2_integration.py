"""Unitree SDK2 integration for OKTIMAS.

Unitree SDK2 (BSD-3-Clause) [538] — optional Python package bridge with OKTIMAS memory.
https://github.com/unitreerobotics/unitree_sdk2

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UNITREE_SDK2_AVAILABLE = False
_UNITREE_SDK2_IMPORT_ERROR = None
try:
    import unitree_sdk2  # type: ignore
    _UNITREE_SDK2_AVAILABLE = True
    _UNITREE_SDK2_IMPORT_ERROR = None
except BaseException as exc:
    _UNITREE_SDK2_AVAILABLE = False
    _UNITREE_SDK2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.unitree_sdk2")
_ENV_REQUIRED = ('UNITREE_SDK2_URL',)


def is_unitree_sdk2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UNITREE_SDK2_AVAILABLE


def unitree_sdk2_memory_add(text: str, namespace: str = "unitree_sdk2") -> str:
    """Store a note in the OKTIMAS memory layer under the Unitree SDK2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unitree_sdk2_memory_search(query: str, namespace: str = "unitree_sdk2", k: int = 3) -> list:
    """Search OKTIMAS memory for Unitree SDK2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unitree_sdk2_get_info() -> dict:
    """Return Unitree SDK2 integration info for discovery/registry."""
    info = {
        "name": "Unitree SDK2",
        "repo": "https://github.com/unitreerobotics/unitree_sdk2",
        "license": "BSD-3-Clause",
        "package": "unitree-sdk2",
        "available": _UNITREE_SDK2_AVAILABLE,
        "load_error": _UNITREE_SDK2_IMPORT_ERROR,
        "capabilities": [
            "is_unitree_sdk2_available",
            "unitree_sdk2_memory_add",
            "unitree_sdk2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_unitree_sdk2_available",
    "unitree_sdk2_memory_add",
    "unitree_sdk2_memory_search",
    "unitree_sdk2_get_info",
]

if _UNITREE_SDK2_AVAILABLE:
    _logger.info("Unitree SDK2 integration loaded")
else:
    _logger.debug("Unitree SDK2 not available - no-op bridge")
