"""FlashAttention integration for OKTIMAS.

FlashAttention (BSD-3-Clause) [B160] — optional Python package bridge with OKTIMAS memory.
https://github.com/Dao-AILab/flash-attention

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FLASH_ATTN_AVAILABLE = False
_FLASH_ATTN_IMPORT_ERROR = None
try:
    import flash_attn  # type: ignore
    _FLASH_ATTN_AVAILABLE = True
    _FLASH_ATTN_IMPORT_ERROR = None
except Exception as exc:
    _FLASH_ATTN_AVAILABLE = False
    _FLASH_ATTN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.flash_attn")
_ENV_REQUIRED = ()


def is_flash_attn_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FLASH_ATTN_AVAILABLE


def flash_attn_memory_add(text: str, namespace: str = "flash_attn") -> str:
    """Store a note in the OKTIMAS memory layer under the FlashAttention namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flash_attn_memory_search(query: str, namespace: str = "flash_attn", k: int = 3) -> list:
    """Search OKTIMAS memory for FlashAttention notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flash_attn_get_info() -> dict:
    """Return FlashAttention integration info for discovery/registry."""
    info = {
        "name": "FlashAttention",
        "repo": "https://github.com/Dao-AILab/flash-attention",
        "license": "BSD-3-Clause",
        "package": "flash-attn",
        "available": _FLASH_ATTN_AVAILABLE,
        "load_error": _FLASH_ATTN_IMPORT_ERROR,
        "capabilities": [
            "is_flash_attn_available",
            "flash_attn_memory_add",
            "flash_attn_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_flash_attn_available",
    "flash_attn_memory_add",
    "flash_attn_memory_search",
    "flash_attn_get_info",
]

if _FLASH_ATTN_AVAILABLE:
    _logger.info("FlashAttention integration loaded")
else:
    _logger.debug("FlashAttention not available - no-op bridge")
