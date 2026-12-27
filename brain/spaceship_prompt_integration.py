"""spaceship-prompt integration for OKTIMAS.

spaceship-prompt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spaceship-prompt/spaceship-prompt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPACESHIP_PROMPT_URL',)
_SPACESHIP_PROMPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPACESHIP_PROMPT_ENDPOINT = _val
        break
_SPACESHIP_PROMPT_AVAILABLE = bool(_SPACESHIP_PROMPT_ENDPOINT)
_SPACESHIP_PROMPT_IMPORT_ERROR = None if _SPACESHIP_PROMPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spaceship-prompt adapter"
)


_logger = logging.getLogger("oktimas.spaceship_prompt")


def is_spaceship_prompt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPACESHIP_PROMPT_AVAILABLE


def spaceship_prompt_memory_add(text: str, namespace: str = "spaceship_prompt") -> str:
    """Store a note in the OKTIMAS memory layer under the spaceship-prompt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spaceship_prompt_memory_search(query: str, namespace: str = "spaceship_prompt", k: int = 3) -> list:
    """Search OKTIMAS memory for spaceship-prompt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spaceship_prompt_get_info() -> dict:
    """Return spaceship-prompt integration info for discovery/registry."""
    return {
        "name": "spaceship-prompt",
        "repo": "https://github.com/spaceship-prompt/spaceship-prompt",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPACESHIP_PROMPT_AVAILABLE,
        "load_error": _SPACESHIP_PROMPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spaceship_prompt_available",
            "spaceship_prompt_memory_add",
            "spaceship_prompt_memory_search",
        ],
    }


__all__ = [
    "is_spaceship_prompt_available",
    "spaceship_prompt_memory_add",
    "spaceship_prompt_memory_search",
    "spaceship_prompt_get_info",
]

if _SPACESHIP_PROMPT_AVAILABLE:
    _logger.info("spaceship-prompt adapter configured")
else:
    _logger.debug("spaceship-prompt adapter not configured")
