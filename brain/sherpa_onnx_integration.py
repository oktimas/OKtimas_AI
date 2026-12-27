"""Sherpa-ONNX integration for OKTIMAS.

Sherpa-ONNX (Apache licensed, as found in the LICENSE file) [212] — optional Python package bridge with OKTIMAS memory.
https://github.com/k2-fsa/sherpa-onnx

License: Apache licensed, as found in the LICENSE file. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SHERPA_ONNX_AVAILABLE = False
_SHERPA_ONNX_IMPORT_ERROR = None
try:
    import sherpa_onnx  # type: ignore
    _SHERPA_ONNX_AVAILABLE = True
    _SHERPA_ONNX_IMPORT_ERROR = None
except BaseException as exc:
    _SHERPA_ONNX_AVAILABLE = False
    _SHERPA_ONNX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sherpa_onnx")
_ENV_REQUIRED = ('SHERPA_ONNX_URL',)


def is_sherpa_onnx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SHERPA_ONNX_AVAILABLE


def sherpa_onnx_memory_add(text: str, namespace: str = "sherpa_onnx") -> str:
    """Store a note in the OKTIMAS memory layer under the Sherpa-ONNX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sherpa_onnx_memory_search(query: str, namespace: str = "sherpa_onnx", k: int = 3) -> list:
    """Search OKTIMAS memory for Sherpa-ONNX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sherpa_onnx_get_info() -> dict:
    """Return Sherpa-ONNX integration info for discovery/registry."""
    info = {
        "name": "Sherpa-ONNX",
        "repo": "https://github.com/k2-fsa/sherpa-onnx",
        "license": "Apache licensed, as found in the LICENSE file",
        "package": "sherpa-onnx",
        "available": _SHERPA_ONNX_AVAILABLE,
        "load_error": _SHERPA_ONNX_IMPORT_ERROR,
        "capabilities": [
            "is_sherpa_onnx_available",
            "sherpa_onnx_memory_add",
            "sherpa_onnx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sherpa_onnx_available",
    "sherpa_onnx_memory_add",
    "sherpa_onnx_memory_search",
    "sherpa_onnx_get_info",
]

if _SHERPA_ONNX_AVAILABLE:
    _logger.info("Sherpa-ONNX integration loaded")
else:
    _logger.debug("Sherpa-ONNX not available - no-op bridge")
