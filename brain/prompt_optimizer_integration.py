"""prompt-optimizer integration for OKTIMAS.

prompt-optimizer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/linshenkx/prompt-optimizer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMPT_OPTIMIZER_URL',)
_PROMPT_OPTIMIZER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPT_OPTIMIZER_ENDPOINT = _val
        break
_PROMPT_OPTIMIZER_AVAILABLE = bool(_PROMPT_OPTIMIZER_ENDPOINT)
_PROMPT_OPTIMIZER_IMPORT_ERROR = None if _PROMPT_OPTIMIZER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the prompt-optimizer adapter"
)


_logger = logging.getLogger("oktimas.prompt_optimizer")


def is_prompt_optimizer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPT_OPTIMIZER_AVAILABLE


def prompt_optimizer_memory_add(text: str, namespace: str = "prompt_optimizer") -> str:
    """Store a note in the OKTIMAS memory layer under the prompt-optimizer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prompt_optimizer_memory_search(query: str, namespace: str = "prompt_optimizer", k: int = 3) -> list:
    """Search OKTIMAS memory for prompt-optimizer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prompt_optimizer_get_info() -> dict:
    """Return prompt-optimizer integration info for discovery/registry."""
    return {
        "name": "prompt-optimizer",
        "repo": "https://github.com/linshenkx/prompt-optimizer",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPT_OPTIMIZER_AVAILABLE,
        "load_error": _PROMPT_OPTIMIZER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prompt_optimizer_available",
            "prompt_optimizer_memory_add",
            "prompt_optimizer_memory_search",
        ],
    }


__all__ = [
    "is_prompt_optimizer_available",
    "prompt_optimizer_memory_add",
    "prompt_optimizer_memory_search",
    "prompt_optimizer_get_info",
]

if _PROMPT_OPTIMIZER_AVAILABLE:
    _logger.info("prompt-optimizer adapter configured")
else:
    _logger.debug("prompt-optimizer adapter not configured")
