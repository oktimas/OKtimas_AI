"""OmniRoute integration for OKTIMAS.

OmniRoute (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cheaper-inference/omniroute

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHEAPER_INFERENCE_OMNIROUTE_URL',)
_CHEAPER_INFERENCE_OMNIROUTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHEAPER_INFERENCE_OMNIROUTE_ENDPOINT = _val
        break
_CHEAPER_INFERENCE_OMNIROUTE_AVAILABLE = bool(_CHEAPER_INFERENCE_OMNIROUTE_ENDPOINT)
_CHEAPER_INFERENCE_OMNIROUTE_IMPORT_ERROR = None if _CHEAPER_INFERENCE_OMNIROUTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OmniRoute adapter"
)


_logger = logging.getLogger("oktimas.cheaper_inference_omniroute")


def is_cheaper_inference_omniroute_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHEAPER_INFERENCE_OMNIROUTE_AVAILABLE


def cheaper_inference_omniroute_memory_add(text: str, namespace: str = "cheaper_inference_omniroute") -> str:
    """Store a note in the OKTIMAS memory layer under the OmniRoute namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cheaper_inference_omniroute_memory_search(query: str, namespace: str = "cheaper_inference_omniroute", k: int = 3) -> list:
    """Search OKTIMAS memory for OmniRoute notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cheaper_inference_omniroute_get_info() -> dict:
    """Return OmniRoute integration info for discovery/registry."""
    return {
        "name": "OmniRoute",
        "repo": "https://github.com/cheaper-inference/omniroute",
        "license": "MIT",
        "kind": "adapter",
        "available": _CHEAPER_INFERENCE_OMNIROUTE_AVAILABLE,
        "load_error": _CHEAPER_INFERENCE_OMNIROUTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cheaper_inference_omniroute_available",
            "cheaper_inference_omniroute_memory_add",
            "cheaper_inference_omniroute_memory_search",
        ],
    }


__all__ = [
    "is_cheaper_inference_omniroute_available",
    "cheaper_inference_omniroute_memory_add",
    "cheaper_inference_omniroute_memory_search",
    "cheaper_inference_omniroute_get_info",
]

if _CHEAPER_INFERENCE_OMNIROUTE_AVAILABLE:
    _logger.info("OmniRoute adapter configured")
else:
    _logger.debug("OmniRoute adapter not configured")
