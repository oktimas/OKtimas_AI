"""peft integration for OKTIMAS.

peft (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/peft

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PEFT_URL',)
_PEFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PEFT_ENDPOINT = _val
        break
_PEFT_AVAILABLE = bool(_PEFT_ENDPOINT)
_PEFT_IMPORT_ERROR = None if _PEFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the peft adapter"
)


_logger = logging.getLogger("oktimas.peft")


def is_peft_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PEFT_AVAILABLE


def peft_memory_add(text: str, namespace: str = "peft") -> str:
    """Store a note in the OKTIMAS memory layer under the peft namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def peft_memory_search(query: str, namespace: str = "peft", k: int = 3) -> list:
    """Search OKTIMAS memory for peft notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def peft_get_info() -> dict:
    """Return peft integration info for discovery/registry."""
    return {
        "name": "peft",
        "repo": "https://github.com/huggingface/peft",
        "license": "unverified",
        "kind": "adapter",
        "available": _PEFT_AVAILABLE,
        "load_error": _PEFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_peft_available",
            "peft_memory_add",
            "peft_memory_search",
        ],
    }


__all__ = [
    "is_peft_available",
    "peft_memory_add",
    "peft_memory_search",
    "peft_get_info",
]

if _PEFT_AVAILABLE:
    _logger.info("peft adapter configured")
else:
    _logger.debug("peft adapter not configured")
