"""TransformerLens integration for OKTIMAS.

TransformerLens (MIT) [B231] — optional Python package bridge with OKTIMAS memory.
https://github.com/TransformerLensOrg/TransformerLens

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TRANSFORMER_LENS_AVAILABLE = False
_TRANSFORMER_LENS_IMPORT_ERROR = None
try:
    import transformer_lens  # type: ignore
    _TRANSFORMER_LENS_AVAILABLE = True
    _TRANSFORMER_LENS_IMPORT_ERROR = None
except Exception as exc:
    _TRANSFORMER_LENS_AVAILABLE = False
    _TRANSFORMER_LENS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.transformer_lens")
_ENV_REQUIRED = ()


def is_transformer_lens_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TRANSFORMER_LENS_AVAILABLE


def transformer_lens_memory_add(text: str, namespace: str = "transformer_lens") -> str:
    """Store a note in the OKTIMAS memory layer under the TransformerLens namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def transformer_lens_memory_search(query: str, namespace: str = "transformer_lens", k: int = 3) -> list:
    """Search OKTIMAS memory for TransformerLens notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def transformer_lens_get_info() -> dict:
    """Return TransformerLens integration info for discovery/registry."""
    info = {
        "name": "TransformerLens",
        "repo": "https://github.com/TransformerLensOrg/TransformerLens",
        "license": "MIT",
        "package": "transformer-lens",
        "available": _TRANSFORMER_LENS_AVAILABLE,
        "load_error": _TRANSFORMER_LENS_IMPORT_ERROR,
        "capabilities": [
            "is_transformer_lens_available",
            "transformer_lens_memory_add",
            "transformer_lens_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_transformer_lens_available",
    "transformer_lens_memory_add",
    "transformer_lens_memory_search",
    "transformer_lens_get_info",
]

if _TRANSFORMER_LENS_AVAILABLE:
    _logger.info("TransformerLens integration loaded")
else:
    _logger.debug("TransformerLens not available - no-op bridge")
