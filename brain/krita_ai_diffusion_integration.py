"""krita-ai-diffusion integration for OKTIMAS.

krita-ai-diffusion (unverified) [1420] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Acly/krita-ai-diffusion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KRITA_AI_DIFFUSION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KRITA_AI_DIFFUSION_ENDPOINT = _val
        break
_KRITA_AI_DIFFUSION_AVAILABLE = bool(_KRITA_AI_DIFFUSION_ENDPOINT)
_KRITA_AI_DIFFUSION_IMPORT_ERROR = None if _KRITA_AI_DIFFUSION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the krita-ai-diffusion adapter"
)


_logger = logging.getLogger("oktimas.krita_ai_diffusion")


def is_krita_ai_diffusion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KRITA_AI_DIFFUSION_AVAILABLE


def krita_ai_diffusion_memory_add(text: str, namespace: str = "krita_ai_diffusion") -> str:
    """Store a note in the OKTIMAS memory layer under the krita-ai-diffusion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def krita_ai_diffusion_memory_search(query: str, namespace: str = "krita_ai_diffusion", k: int = 3) -> list:
    """Search OKTIMAS memory for krita-ai-diffusion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def krita_ai_diffusion_get_info() -> dict:
    """Return krita-ai-diffusion integration info for discovery/registry."""
    return {
        "name": "krita-ai-diffusion",
        "repo": "https://github.com/Acly/krita-ai-diffusion",
        "license": "unverified",
        "kind": "adapter",
        "available": _KRITA_AI_DIFFUSION_AVAILABLE,
        "load_error": _KRITA_AI_DIFFUSION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_krita_ai_diffusion_available",
            "krita_ai_diffusion_memory_add",
            "krita_ai_diffusion_memory_search",
        ],
    }


__all__ = [
    "is_krita_ai_diffusion_available",
    "krita_ai_diffusion_memory_add",
    "krita_ai_diffusion_memory_search",
    "krita_ai_diffusion_get_info",
]

if _KRITA_AI_DIFFUSION_AVAILABLE:
    _logger.info("krita-ai-diffusion adapter configured")
else:
    _logger.debug("krita-ai-diffusion adapter not configured")
