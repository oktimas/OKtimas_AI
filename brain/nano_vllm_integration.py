"""nano-vllm integration for OKTIMAS.

nano-vllm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GeeeekExplorer/nano-vllm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NANO_VLLM_URL',)
_NANO_VLLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NANO_VLLM_ENDPOINT = _val
        break
_NANO_VLLM_AVAILABLE = bool(_NANO_VLLM_ENDPOINT)
_NANO_VLLM_IMPORT_ERROR = None if _NANO_VLLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nano-vllm adapter"
)


_logger = logging.getLogger("oktimas.nano_vllm")


def is_nano_vllm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NANO_VLLM_AVAILABLE


def nano_vllm_memory_add(text: str, namespace: str = "nano_vllm") -> str:
    """Store a note in the OKTIMAS memory layer under the nano-vllm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nano_vllm_memory_search(query: str, namespace: str = "nano_vllm", k: int = 3) -> list:
    """Search OKTIMAS memory for nano-vllm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nano_vllm_get_info() -> dict:
    """Return nano-vllm integration info for discovery/registry."""
    return {
        "name": "nano-vllm",
        "repo": "https://github.com/GeeeekExplorer/nano-vllm",
        "license": "unverified",
        "kind": "adapter",
        "available": _NANO_VLLM_AVAILABLE,
        "load_error": _NANO_VLLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nano_vllm_available",
            "nano_vllm_memory_add",
            "nano_vllm_memory_search",
        ],
    }


__all__ = [
    "is_nano_vllm_available",
    "nano_vllm_memory_add",
    "nano_vllm_memory_search",
    "nano_vllm_get_info",
]

if _NANO_VLLM_AVAILABLE:
    _logger.info("nano-vllm adapter configured")
else:
    _logger.debug("nano-vllm adapter not configured")
