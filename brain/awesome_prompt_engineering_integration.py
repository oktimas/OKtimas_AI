"""Awesome Prompt Engineering integration for OKTIMAS.

Awesome Prompt Engineering (unverified) [B118] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/promptslab/Awesome-Prompt-Engineering

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APE_DIR',)
_AWESOME_PROMPT_ENGINEERING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_PROMPT_ENGINEERING_ENDPOINT = _val
        break
_AWESOME_PROMPT_ENGINEERING_AVAILABLE = bool(_AWESOME_PROMPT_ENGINEERING_ENDPOINT)
_AWESOME_PROMPT_ENGINEERING_IMPORT_ERROR = None if _AWESOME_PROMPT_ENGINEERING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Awesome Prompt Engineering adapter"
)


_logger = logging.getLogger("oktimas.awesome_prompt_engineering")


def is_awesome_prompt_engineering_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_PROMPT_ENGINEERING_AVAILABLE


def awesome_prompt_engineering_memory_add(text: str, namespace: str = "awesome_prompt_engineering") -> str:
    """Store a note in the OKTIMAS memory layer under the Awesome Prompt Engineering namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_prompt_engineering_memory_search(query: str, namespace: str = "awesome_prompt_engineering", k: int = 3) -> list:
    """Search OKTIMAS memory for Awesome Prompt Engineering notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_prompt_engineering_get_info() -> dict:
    """Return Awesome Prompt Engineering integration info for discovery/registry."""
    return {
        "name": "Awesome Prompt Engineering",
        "repo": "https://github.com/promptslab/Awesome-Prompt-Engineering",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_PROMPT_ENGINEERING_AVAILABLE,
        "load_error": _AWESOME_PROMPT_ENGINEERING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_prompt_engineering_available",
            "awesome_prompt_engineering_memory_add",
            "awesome_prompt_engineering_memory_search",
        ],
    }


__all__ = [
    "is_awesome_prompt_engineering_available",
    "awesome_prompt_engineering_memory_add",
    "awesome_prompt_engineering_memory_search",
    "awesome_prompt_engineering_get_info",
]

if _AWESOME_PROMPT_ENGINEERING_AVAILABLE:
    _logger.info("Awesome Prompt Engineering adapter configured")
else:
    _logger.debug("Awesome Prompt Engineering adapter not configured")
