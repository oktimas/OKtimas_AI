"""cli integration for OKTIMAS.

cli (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/googleworkspace/cli

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLEWORKSPACE_CLI_URL',)
_GOOGLEWORKSPACE_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLEWORKSPACE_CLI_ENDPOINT = _val
        break
_GOOGLEWORKSPACE_CLI_AVAILABLE = bool(_GOOGLEWORKSPACE_CLI_ENDPOINT)
_GOOGLEWORKSPACE_CLI_IMPORT_ERROR = None if _GOOGLEWORKSPACE_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cli adapter"
)


_logger = logging.getLogger("oktimas.googleworkspace_cli")


def is_googleworkspace_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLEWORKSPACE_CLI_AVAILABLE


def googleworkspace_cli_memory_add(text: str, namespace: str = "googleworkspace_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def googleworkspace_cli_memory_search(query: str, namespace: str = "googleworkspace_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def googleworkspace_cli_get_info() -> dict:
    """Return cli integration info for discovery/registry."""
    return {
        "name": "cli",
        "repo": "https://github.com/googleworkspace/cli",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GOOGLEWORKSPACE_CLI_AVAILABLE,
        "load_error": _GOOGLEWORKSPACE_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_googleworkspace_cli_available",
            "googleworkspace_cli_memory_add",
            "googleworkspace_cli_memory_search",
        ],
    }


__all__ = [
    "is_googleworkspace_cli_available",
    "googleworkspace_cli_memory_add",
    "googleworkspace_cli_memory_search",
    "googleworkspace_cli_get_info",
]

if _GOOGLEWORKSPACE_CLI_AVAILABLE:
    _logger.info("cli adapter configured")
else:
    _logger.debug("cli adapter not configured")
