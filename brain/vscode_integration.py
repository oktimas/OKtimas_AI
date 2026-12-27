"""VS Code integration for OKTIMAS.

VS Code (unverified) [454] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/vscode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VSCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VSCODE_ENDPOINT = _val
        break
_VSCODE_AVAILABLE = bool(_VSCODE_ENDPOINT)
_VSCODE_IMPORT_ERROR = None if _VSCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VS Code adapter"
)


_logger = logging.getLogger("oktimas.vscode")


def is_vscode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VSCODE_AVAILABLE


def vscode_memory_add(text: str, namespace: str = "vscode") -> str:
    """Store a note in the OKTIMAS memory layer under the VS Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vscode_memory_search(query: str, namespace: str = "vscode", k: int = 3) -> list:
    """Search OKTIMAS memory for VS Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vscode_get_info() -> dict:
    """Return VS Code integration info for discovery/registry."""
    return {
        "name": "VS Code",
        "repo": "https://github.com/microsoft/vscode",
        "license": "unverified",
        "kind": "adapter",
        "available": _VSCODE_AVAILABLE,
        "load_error": _VSCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vscode_available",
            "vscode_memory_add",
            "vscode_memory_search",
        ],
    }


__all__ = [
    "is_vscode_available",
    "vscode_memory_add",
    "vscode_memory_search",
    "vscode_get_info",
]

if _VSCODE_AVAILABLE:
    _logger.info("VS Code adapter configured")
else:
    _logger.debug("VS Code adapter not configured")
