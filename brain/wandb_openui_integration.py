"""openui integration for OKTIMAS.

openui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wandb/openui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WANDB_OPENUI_URL',)
_WANDB_OPENUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WANDB_OPENUI_ENDPOINT = _val
        break
_WANDB_OPENUI_AVAILABLE = bool(_WANDB_OPENUI_ENDPOINT)
_WANDB_OPENUI_IMPORT_ERROR = None if _WANDB_OPENUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openui adapter"
)


_logger = logging.getLogger("oktimas.wandb_openui")


def is_wandb_openui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WANDB_OPENUI_AVAILABLE


def wandb_openui_memory_add(text: str, namespace: str = "wandb_openui") -> str:
    """Store a note in the OKTIMAS memory layer under the openui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wandb_openui_memory_search(query: str, namespace: str = "wandb_openui", k: int = 3) -> list:
    """Search OKTIMAS memory for openui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wandb_openui_get_info() -> dict:
    """Return openui integration info for discovery/registry."""
    return {
        "name": "openui",
        "repo": "https://github.com/wandb/openui",
        "license": "unverified",
        "kind": "adapter",
        "available": _WANDB_OPENUI_AVAILABLE,
        "load_error": _WANDB_OPENUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wandb_openui_available",
            "wandb_openui_memory_add",
            "wandb_openui_memory_search",
        ],
    }


__all__ = [
    "is_wandb_openui_available",
    "wandb_openui_memory_add",
    "wandb_openui_memory_search",
    "wandb_openui_get_info",
]

if _WANDB_OPENUI_AVAILABLE:
    _logger.info("openui adapter configured")
else:
    _logger.debug("openui adapter not configured")
