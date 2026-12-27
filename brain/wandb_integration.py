"""Weights & Biases integration for OKTIMAS.

Weights & Biases (MIT) [B333] — optional Python package bridge with OKTIMAS memory.
https://github.com/wandb/wandb

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WANDB_AVAILABLE = False
_WANDB_IMPORT_ERROR = None
try:
    import wandb  # type: ignore
    _WANDB_AVAILABLE = True
    _WANDB_IMPORT_ERROR = None
except Exception as exc:
    _WANDB_AVAILABLE = False
    _WANDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.wandb")
_ENV_REQUIRED = ('WANDB_API_KEY',)


def is_wandb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WANDB_AVAILABLE


def wandb_memory_add(text: str, namespace: str = "wandb") -> str:
    """Store a note in the OKTIMAS memory layer under the Weights & Biases namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wandb_memory_search(query: str, namespace: str = "wandb", k: int = 3) -> list:
    """Search OKTIMAS memory for Weights & Biases notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wandb_get_info() -> dict:
    """Return Weights & Biases integration info for discovery/registry."""
    info = {
        "name": "Weights & Biases",
        "repo": "https://github.com/wandb/wandb",
        "license": "MIT",
        "package": "wandb",
        "available": _WANDB_AVAILABLE,
        "load_error": _WANDB_IMPORT_ERROR,
        "capabilities": [
            "is_wandb_available",
            "wandb_memory_add",
            "wandb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_wandb_available",
    "wandb_memory_add",
    "wandb_memory_search",
    "wandb_get_info",
]

if _WANDB_AVAILABLE:
    _logger.info("Weights & Biases integration loaded")
else:
    _logger.debug("Weights & Biases not available - no-op bridge")
