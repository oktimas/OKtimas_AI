"""openvino integration for OKTIMAS.

openvino (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openvinotoolkit/openvino

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENVINOTOOLKIT_OPENVINO_URL',)
_OPENVINOTOOLKIT_OPENVINO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVINOTOOLKIT_OPENVINO_ENDPOINT = _val
        break
_OPENVINOTOOLKIT_OPENVINO_AVAILABLE = bool(_OPENVINOTOOLKIT_OPENVINO_ENDPOINT)
_OPENVINOTOOLKIT_OPENVINO_IMPORT_ERROR = None if _OPENVINOTOOLKIT_OPENVINO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openvino adapter"
)


_logger = logging.getLogger("oktimas.openvinotoolkit_openvino")


def is_openvinotoolkit_openvino_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVINOTOOLKIT_OPENVINO_AVAILABLE


def openvinotoolkit_openvino_memory_add(text: str, namespace: str = "openvinotoolkit_openvino") -> str:
    """Store a note in the OKTIMAS memory layer under the openvino namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvinotoolkit_openvino_memory_search(query: str, namespace: str = "openvinotoolkit_openvino", k: int = 3) -> list:
    """Search OKTIMAS memory for openvino notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvinotoolkit_openvino_get_info() -> dict:
    """Return openvino integration info for discovery/registry."""
    return {
        "name": "openvino",
        "repo": "https://github.com/openvinotoolkit/openvino",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENVINOTOOLKIT_OPENVINO_AVAILABLE,
        "load_error": _OPENVINOTOOLKIT_OPENVINO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvinotoolkit_openvino_available",
            "openvinotoolkit_openvino_memory_add",
            "openvinotoolkit_openvino_memory_search",
        ],
    }


__all__ = [
    "is_openvinotoolkit_openvino_available",
    "openvinotoolkit_openvino_memory_add",
    "openvinotoolkit_openvino_memory_search",
    "openvinotoolkit_openvino_get_info",
]

if _OPENVINOTOOLKIT_OPENVINO_AVAILABLE:
    _logger.info("openvino adapter configured")
else:
    _logger.debug("openvino adapter not configured")
