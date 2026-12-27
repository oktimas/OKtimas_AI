"""GPT-SoVITS integration for OKTIMAS.

GPT-SoVITS (unverified) [711] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RVC-Boss/GPT-SoVITS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GPT_SOVITS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPT_SOVITS_ENDPOINT = _val
        break
_GPT_SOVITS_AVAILABLE = bool(_GPT_SOVITS_ENDPOINT)
_GPT_SOVITS_IMPORT_ERROR = None if _GPT_SOVITS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GPT-SoVITS adapter"
)


_logger = logging.getLogger("oktimas.gpt_sovits")


def is_gpt_sovits_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPT_SOVITS_AVAILABLE


def gpt_sovits_memory_add(text: str, namespace: str = "gpt_sovits") -> str:
    """Store a note in the OKTIMAS memory layer under the GPT-SoVITS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_sovits_memory_search(query: str, namespace: str = "gpt_sovits", k: int = 3) -> list:
    """Search OKTIMAS memory for GPT-SoVITS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt_sovits_get_info() -> dict:
    """Return GPT-SoVITS integration info for discovery/registry."""
    return {
        "name": "GPT-SoVITS",
        "repo": "https://github.com/RVC-Boss/GPT-SoVITS",
        "license": "unverified",
        "kind": "adapter",
        "available": _GPT_SOVITS_AVAILABLE,
        "load_error": _GPT_SOVITS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpt_sovits_available",
            "gpt_sovits_memory_add",
            "gpt_sovits_memory_search",
        ],
    }


__all__ = [
    "is_gpt_sovits_available",
    "gpt_sovits_memory_add",
    "gpt_sovits_memory_search",
    "gpt_sovits_get_info",
]

if _GPT_SOVITS_AVAILABLE:
    _logger.info("GPT-SoVITS adapter configured")
else:
    _logger.debug("GPT-SoVITS adapter not configured")
