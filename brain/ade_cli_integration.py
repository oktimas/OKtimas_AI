"""ade-cli integration for OKTIMAS.

ade-cli (Apache-2.0) [120] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/landing-ai/ade-cli

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADE_CLI_URL',)
_ADE_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADE_CLI_ENDPOINT = _val
        break
_ADE_CLI_AVAILABLE = bool(_ADE_CLI_ENDPOINT)
_ADE_CLI_IMPORT_ERROR = None if _ADE_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ade-cli adapter"
)


_logger = logging.getLogger("oktimas.ade_cli")


def is_ade_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADE_CLI_AVAILABLE


def ade_cli_memory_add(text: str, namespace: str = "ade_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the ade-cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ade_cli_memory_search(query: str, namespace: str = "ade_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for ade-cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ade_cli_get_info() -> dict:
    """Return ade-cli integration info for discovery/registry."""
    return {
        "name": "ade-cli",
        "repo": "https://github.com/landing-ai/ade-cli",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ADE_CLI_AVAILABLE,
        "load_error": _ADE_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ade_cli_available",
            "ade_cli_memory_add",
            "ade_cli_memory_search",
        ],
    }


__all__ = [
    "is_ade_cli_available",
    "ade_cli_memory_add",
    "ade_cli_memory_search",
    "ade_cli_get_info",
]

if _ADE_CLI_AVAILABLE:
    _logger.info("ade-cli adapter configured")
else:
    _logger.debug("ade-cli adapter not configured")
