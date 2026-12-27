"""Smithery CLI integration for OKTIMAS.

Smithery CLI (unverified) [587] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arcadeai-labs/smithery-cli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SMITHERY_CLI_URL',)
_SMITHERY_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SMITHERY_CLI_ENDPOINT = _val
        break
_SMITHERY_CLI_AVAILABLE = bool(_SMITHERY_CLI_ENDPOINT)
_SMITHERY_CLI_IMPORT_ERROR = None if _SMITHERY_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Smithery CLI adapter"
)


_logger = logging.getLogger("oktimas.smithery_cli")


def is_smithery_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SMITHERY_CLI_AVAILABLE


def smithery_cli_memory_add(text: str, namespace: str = "smithery_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the Smithery CLI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def smithery_cli_memory_search(query: str, namespace: str = "smithery_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for Smithery CLI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def smithery_cli_get_info() -> dict:
    """Return Smithery CLI integration info for discovery/registry."""
    return {
        "name": "Smithery CLI",
        "repo": "https://github.com/arcadeai-labs/smithery-cli",
        "license": "unverified",
        "kind": "adapter",
        "available": _SMITHERY_CLI_AVAILABLE,
        "load_error": _SMITHERY_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_smithery_cli_available",
            "smithery_cli_memory_add",
            "smithery_cli_memory_search",
        ],
    }


__all__ = [
    "is_smithery_cli_available",
    "smithery_cli_memory_add",
    "smithery_cli_memory_search",
    "smithery_cli_get_info",
]

if _SMITHERY_CLI_AVAILABLE:
    _logger.info("Smithery CLI adapter configured")
else:
    _logger.debug("Smithery CLI adapter not configured")
