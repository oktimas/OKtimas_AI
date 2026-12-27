"""Prompt_Engineering integration for OKTIMAS.

Prompt_Engineering (unverified) [1365] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NirDiamant/Prompt_Engineering

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PROMPT_ENGINEERING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPT_ENGINEERING_ENDPOINT = _val
        break
_PROMPT_ENGINEERING_AVAILABLE = bool(_PROMPT_ENGINEERING_ENDPOINT)
_PROMPT_ENGINEERING_IMPORT_ERROR = None if _PROMPT_ENGINEERING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Prompt_Engineering adapter"
)


_logger = logging.getLogger("oktimas.prompt_engineering")


def is_prompt_engineering_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPT_ENGINEERING_AVAILABLE


def prompt_engineering_memory_add(text: str, namespace: str = "prompt_engineering") -> str:
    """Store a note in the OKTIMAS memory layer under the Prompt_Engineering namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prompt_engineering_memory_search(query: str, namespace: str = "prompt_engineering", k: int = 3) -> list:
    """Search OKTIMAS memory for Prompt_Engineering notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prompt_engineering_get_info() -> dict:
    """Return Prompt_Engineering integration info for discovery/registry."""
    return {
        "name": "Prompt_Engineering",
        "repo": "https://github.com/NirDiamant/Prompt_Engineering",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPT_ENGINEERING_AVAILABLE,
        "load_error": _PROMPT_ENGINEERING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prompt_engineering_available",
            "prompt_engineering_memory_add",
            "prompt_engineering_memory_search",
        ],
    }


__all__ = [
    "is_prompt_engineering_available",
    "prompt_engineering_memory_add",
    "prompt_engineering_memory_search",
    "prompt_engineering_get_info",
]

if _PROMPT_ENGINEERING_AVAILABLE:
    _logger.info("Prompt_Engineering adapter configured")
else:
    _logger.debug("Prompt_Engineering adapter not configured")
