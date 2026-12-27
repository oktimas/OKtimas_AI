"""prompt-master integration for OKTIMAS.

prompt-master (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nidhinjs/prompt-master

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMPT_MASTER_URL',)
_PROMPT_MASTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPT_MASTER_ENDPOINT = _val
        break
_PROMPT_MASTER_AVAILABLE = bool(_PROMPT_MASTER_ENDPOINT)
_PROMPT_MASTER_IMPORT_ERROR = None if _PROMPT_MASTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the prompt-master adapter"
)


_logger = logging.getLogger("oktimas.prompt_master")


def is_prompt_master_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPT_MASTER_AVAILABLE


def prompt_master_memory_add(text: str, namespace: str = "prompt_master") -> str:
    """Store a note in the OKTIMAS memory layer under the prompt-master namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prompt_master_memory_search(query: str, namespace: str = "prompt_master", k: int = 3) -> list:
    """Search OKTIMAS memory for prompt-master notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prompt_master_get_info() -> dict:
    """Return prompt-master integration info for discovery/registry."""
    return {
        "name": "prompt-master",
        "repo": "https://github.com/nidhinjs/prompt-master",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPT_MASTER_AVAILABLE,
        "load_error": _PROMPT_MASTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prompt_master_available",
            "prompt_master_memory_add",
            "prompt_master_memory_search",
        ],
    }


__all__ = [
    "is_prompt_master_available",
    "prompt_master_memory_add",
    "prompt_master_memory_search",
    "prompt_master_get_info",
]

if _PROMPT_MASTER_AVAILABLE:
    _logger.info("prompt-master adapter configured")
else:
    _logger.debug("prompt-master adapter not configured")
