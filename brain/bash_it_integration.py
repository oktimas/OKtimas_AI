"""bash-it integration for OKTIMAS.

bash-it (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Bash-it/bash-it

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BASH_IT_URL',)
_BASH_IT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BASH_IT_ENDPOINT = _val
        break
_BASH_IT_AVAILABLE = bool(_BASH_IT_ENDPOINT)
_BASH_IT_IMPORT_ERROR = None if _BASH_IT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bash-it adapter"
)


_logger = logging.getLogger("oktimas.bash_it")


def is_bash_it_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BASH_IT_AVAILABLE


def bash_it_memory_add(text: str, namespace: str = "bash_it") -> str:
    """Store a note in the OKTIMAS memory layer under the bash-it namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bash_it_memory_search(query: str, namespace: str = "bash_it", k: int = 3) -> list:
    """Search OKTIMAS memory for bash-it notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bash_it_get_info() -> dict:
    """Return bash-it integration info for discovery/registry."""
    return {
        "name": "bash-it",
        "repo": "https://github.com/Bash-it/bash-it",
        "license": "unverified",
        "kind": "adapter",
        "available": _BASH_IT_AVAILABLE,
        "load_error": _BASH_IT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bash_it_available",
            "bash_it_memory_add",
            "bash_it_memory_search",
        ],
    }


__all__ = [
    "is_bash_it_available",
    "bash_it_memory_add",
    "bash_it_memory_search",
    "bash_it_get_info",
]

if _BASH_IT_AVAILABLE:
    _logger.info("bash-it adapter configured")
else:
    _logger.debug("bash-it adapter not configured")
