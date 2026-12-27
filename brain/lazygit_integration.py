"""lazygit integration for OKTIMAS.

lazygit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jesseduffield/lazygit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LAZYGIT_URL',)
_LAZYGIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LAZYGIT_ENDPOINT = _val
        break
_LAZYGIT_AVAILABLE = bool(_LAZYGIT_ENDPOINT)
_LAZYGIT_IMPORT_ERROR = None if _LAZYGIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lazygit adapter"
)


_logger = logging.getLogger("oktimas.lazygit")


def is_lazygit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LAZYGIT_AVAILABLE


def lazygit_memory_add(text: str, namespace: str = "lazygit") -> str:
    """Store a note in the OKTIMAS memory layer under the lazygit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lazygit_memory_search(query: str, namespace: str = "lazygit", k: int = 3) -> list:
    """Search OKTIMAS memory for lazygit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lazygit_get_info() -> dict:
    """Return lazygit integration info for discovery/registry."""
    return {
        "name": "lazygit",
        "repo": "https://github.com/jesseduffield/lazygit",
        "license": "unverified",
        "kind": "adapter",
        "available": _LAZYGIT_AVAILABLE,
        "load_error": _LAZYGIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lazygit_available",
            "lazygit_memory_add",
            "lazygit_memory_search",
        ],
    }


__all__ = [
    "is_lazygit_available",
    "lazygit_memory_add",
    "lazygit_memory_search",
    "lazygit_get_info",
]

if _LAZYGIT_AVAILABLE:
    _logger.info("lazygit adapter configured")
else:
    _logger.debug("lazygit adapter not configured")
