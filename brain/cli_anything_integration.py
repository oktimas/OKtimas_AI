"""CLI-Anything integration for OKTIMAS.

CLI-Anything (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HKUDS/CLI-Anything

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLI_ANYTHING_URL',)
_CLI_ANYTHING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLI_ANYTHING_ENDPOINT = _val
        break
_CLI_ANYTHING_AVAILABLE = bool(_CLI_ANYTHING_ENDPOINT)
_CLI_ANYTHING_IMPORT_ERROR = None if _CLI_ANYTHING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CLI-Anything adapter"
)


_logger = logging.getLogger("oktimas.cli_anything")


def is_cli_anything_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLI_ANYTHING_AVAILABLE


def cli_anything_memory_add(text: str, namespace: str = "cli_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the CLI-Anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cli_anything_memory_search(query: str, namespace: str = "cli_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for CLI-Anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cli_anything_get_info() -> dict:
    """Return CLI-Anything integration info for discovery/registry."""
    return {
        "name": "CLI-Anything",
        "repo": "https://github.com/HKUDS/CLI-Anything",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLI_ANYTHING_AVAILABLE,
        "load_error": _CLI_ANYTHING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cli_anything_available",
            "cli_anything_memory_add",
            "cli_anything_memory_search",
        ],
    }


__all__ = [
    "is_cli_anything_available",
    "cli_anything_memory_add",
    "cli_anything_memory_search",
    "cli_anything_get_info",
]

if _CLI_ANYTHING_AVAILABLE:
    _logger.info("CLI-Anything adapter configured")
else:
    _logger.debug("CLI-Anything adapter not configured")
