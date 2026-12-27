"""mlx-audio integration for OKTIMAS.

mlx-audio (MIT) [54] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Neywa-Labs/mlx-audio

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLX_AUDIO_URL',)
_MLX_AUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLX_AUDIO_ENDPOINT = _val
        break
_MLX_AUDIO_AVAILABLE = bool(_MLX_AUDIO_ENDPOINT)
_MLX_AUDIO_IMPORT_ERROR = None if _MLX_AUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mlx-audio adapter"
)


_logger = logging.getLogger("oktimas.mlx_audio")


def is_mlx_audio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLX_AUDIO_AVAILABLE


def mlx_audio_memory_add(text: str, namespace: str = "mlx_audio") -> str:
    """Store a note in the OKTIMAS memory layer under the mlx-audio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlx_audio_memory_search(query: str, namespace: str = "mlx_audio", k: int = 3) -> list:
    """Search OKTIMAS memory for mlx-audio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlx_audio_get_info() -> dict:
    """Return mlx-audio integration info for discovery/registry."""
    return {
        "name": "mlx-audio",
        "repo": "https://github.com/Neywa-Labs/mlx-audio",
        "license": "MIT",
        "kind": "adapter",
        "available": _MLX_AUDIO_AVAILABLE,
        "load_error": _MLX_AUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlx_audio_available",
            "mlx_audio_memory_add",
            "mlx_audio_memory_search",
        ],
    }


__all__ = [
    "is_mlx_audio_available",
    "mlx_audio_memory_add",
    "mlx_audio_memory_search",
    "mlx_audio_get_info",
]

if _MLX_AUDIO_AVAILABLE:
    _logger.info("mlx-audio adapter configured")
else:
    _logger.debug("mlx-audio adapter not configured")
