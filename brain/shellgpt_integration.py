"""ShellGPT integration for OKTIMAS.

ShellGPT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ther1d/shell_gpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHELLGPT_URL',)
_SHELLGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHELLGPT_ENDPOINT = _val
        break
_SHELLGPT_AVAILABLE = bool(_SHELLGPT_ENDPOINT)
_SHELLGPT_IMPORT_ERROR = None if _SHELLGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ShellGPT adapter"
)


_logger = logging.getLogger("oktimas.shellgpt")


def is_shellgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHELLGPT_AVAILABLE


def shellgpt_memory_add(text: str, namespace: str = "shellgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the ShellGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shellgpt_memory_search(query: str, namespace: str = "shellgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for ShellGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shellgpt_get_info() -> dict:
    """Return ShellGPT integration info for discovery/registry."""
    return {
        "name": "ShellGPT",
        "repo": "https://github.com/ther1d/shell_gpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHELLGPT_AVAILABLE,
        "load_error": _SHELLGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shellgpt_available",
            "shellgpt_memory_add",
            "shellgpt_memory_search",
        ],
    }


__all__ = [
    "is_shellgpt_available",
    "shellgpt_memory_add",
    "shellgpt_memory_search",
    "shellgpt_get_info",
]

if _SHELLGPT_AVAILABLE:
    _logger.info("ShellGPT adapter configured")
else:
    _logger.debug("ShellGPT adapter not configured")
