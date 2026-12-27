"""GitHub CLI integration for OKTIMAS.

GitHub CLI (unverified) [470] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cli/cli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLI_ENDPOINT = _val
        break
_CLI_AVAILABLE = bool(_CLI_ENDPOINT)
_CLI_IMPORT_ERROR = None if _CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GitHub CLI adapter"
)


_logger = logging.getLogger("oktimas.cli")


def is_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLI_AVAILABLE


def cli_memory_add(text: str, namespace: str = "cli") -> str:
    """Store a note in the OKTIMAS memory layer under the GitHub CLI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cli_memory_search(query: str, namespace: str = "cli", k: int = 3) -> list:
    """Search OKTIMAS memory for GitHub CLI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cli_get_info() -> dict:
    """Return GitHub CLI integration info for discovery/registry."""
    return {
        "name": "GitHub CLI",
        "repo": "https://github.com/cli/cli",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLI_AVAILABLE,
        "load_error": _CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cli_available",
            "cli_memory_add",
            "cli_memory_search",
        ],
    }


__all__ = [
    "is_cli_available",
    "cli_memory_add",
    "cli_memory_search",
    "cli_get_info",
]

if _CLI_AVAILABLE:
    _logger.info("GitHub CLI adapter configured")
else:
    _logger.debug("GitHub CLI adapter not configured")
