"""Adversarial Robustness Toolbox integration for OKTIMAS.

Adversarial Robustness Toolbox (MIT) [B221] — optional Python package bridge with OKTIMAS memory.
https://github.com/Trusted-AI/adversarial-robustness-toolbox

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ART_AVAILABLE = False
_ART_IMPORT_ERROR = None
try:
    import art  # type: ignore
    _ART_AVAILABLE = True
    _ART_IMPORT_ERROR = None
except Exception as exc:
    _ART_AVAILABLE = False
    _ART_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.art")
_ENV_REQUIRED = ()


def is_art_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ART_AVAILABLE


def art_memory_add(text: str, namespace: str = "art") -> str:
    """Store a note in the OKTIMAS memory layer under the Adversarial Robustness Toolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def art_memory_search(query: str, namespace: str = "art", k: int = 3) -> list:
    """Search OKTIMAS memory for Adversarial Robustness Toolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def art_get_info() -> dict:
    """Return Adversarial Robustness Toolbox integration info for discovery/registry."""
    info = {
        "name": "Adversarial Robustness Toolbox",
        "repo": "https://github.com/Trusted-AI/adversarial-robustness-toolbox",
        "license": "MIT",
        "package": "adversarial-robustness-toolbox",
        "available": _ART_AVAILABLE,
        "load_error": _ART_IMPORT_ERROR,
        "capabilities": [
            "is_art_available",
            "art_memory_add",
            "art_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_art_available",
    "art_memory_add",
    "art_memory_search",
    "art_get_info",
]

if _ART_AVAILABLE:
    _logger.info("Adversarial Robustness Toolbox integration loaded")
else:
    _logger.debug("Adversarial Robustness Toolbox not available - no-op bridge")
