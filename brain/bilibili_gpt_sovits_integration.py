"""GPT-SoVITS integration for OKTIMAS.

GPT-SoVITS (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bilibili/gpt-sovits

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BILIBILI_GPT_SOVITS_URL',)
_BILIBILI_GPT_SOVITS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BILIBILI_GPT_SOVITS_ENDPOINT = _val
        break
_BILIBILI_GPT_SOVITS_AVAILABLE = bool(_BILIBILI_GPT_SOVITS_ENDPOINT)
_BILIBILI_GPT_SOVITS_IMPORT_ERROR = None if _BILIBILI_GPT_SOVITS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GPT-SoVITS adapter"
)


_logger = logging.getLogger("oktimas.bilibili_gpt_sovits")


def is_bilibili_gpt_sovits_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BILIBILI_GPT_SOVITS_AVAILABLE


def bilibili_gpt_sovits_memory_add(text: str, namespace: str = "bilibili_gpt_sovits") -> str:
    """Store a note in the OKTIMAS memory layer under the GPT-SoVITS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bilibili_gpt_sovits_memory_search(query: str, namespace: str = "bilibili_gpt_sovits", k: int = 3) -> list:
    """Search OKTIMAS memory for GPT-SoVITS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bilibili_gpt_sovits_get_info() -> dict:
    """Return GPT-SoVITS integration info for discovery/registry."""
    return {
        "name": "GPT-SoVITS",
        "repo": "https://github.com/bilibili/gpt-sovits",
        "license": "MIT",
        "kind": "adapter",
        "available": _BILIBILI_GPT_SOVITS_AVAILABLE,
        "load_error": _BILIBILI_GPT_SOVITS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bilibili_gpt_sovits_available",
            "bilibili_gpt_sovits_memory_add",
            "bilibili_gpt_sovits_memory_search",
        ],
    }


__all__ = [
    "is_bilibili_gpt_sovits_available",
    "bilibili_gpt_sovits_memory_add",
    "bilibili_gpt_sovits_memory_search",
    "bilibili_gpt_sovits_get_info",
]

if _BILIBILI_GPT_SOVITS_AVAILABLE:
    _logger.info("GPT-SoVITS adapter configured")
else:
    _logger.debug("GPT-SoVITS adapter not configured")
