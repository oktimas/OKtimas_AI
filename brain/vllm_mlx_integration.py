"""vllm-mlx integration for OKTIMAS.

vllm-mlx (Apache-2.0) [133] — optional Python package bridge with OKTIMAS memory.
https://github.com/waybarrios/vllm-mlx

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VLLM_MLX_AVAILABLE = False
_VLLM_MLX_IMPORT_ERROR = None
try:
    import vllm_mlx  # type: ignore
    _VLLM_MLX_AVAILABLE = True
    _VLLM_MLX_IMPORT_ERROR = None
except BaseException as exc:
    _VLLM_MLX_AVAILABLE = False
    _VLLM_MLX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vllm_mlx")
_ENV_REQUIRED = ('VLLM_MLX_URL',)


def is_vllm_mlx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VLLM_MLX_AVAILABLE


def vllm_mlx_memory_add(text: str, namespace: str = "vllm_mlx") -> str:
    """Store a note in the OKTIMAS memory layer under the vllm-mlx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vllm_mlx_memory_search(query: str, namespace: str = "vllm_mlx", k: int = 3) -> list:
    """Search OKTIMAS memory for vllm-mlx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vllm_mlx_get_info() -> dict:
    """Return vllm-mlx integration info for discovery/registry."""
    info = {
        "name": "vllm-mlx",
        "repo": "https://github.com/waybarrios/vllm-mlx",
        "license": "Apache-2.0",
        "package": "vllm-mlx",
        "available": _VLLM_MLX_AVAILABLE,
        "load_error": _VLLM_MLX_IMPORT_ERROR,
        "capabilities": [
            "is_vllm_mlx_available",
            "vllm_mlx_memory_add",
            "vllm_mlx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vllm_mlx_available",
    "vllm_mlx_memory_add",
    "vllm_mlx_memory_search",
    "vllm_mlx_get_info",
]

if _VLLM_MLX_AVAILABLE:
    _logger.info("vllm-mlx integration loaded")
else:
    _logger.debug("vllm-mlx not available - no-op bridge")
