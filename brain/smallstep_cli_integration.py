"""smallstep/cli integration for OKTIMAS.

smallstep/cli (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/smallstep/cli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SMALLSTEP_CLI_URL',)
_SMALLSTEP_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SMALLSTEP_CLI_ENDPOINT = _val
        break
_SMALLSTEP_CLI_AVAILABLE = bool(_SMALLSTEP_CLI_ENDPOINT)
_SMALLSTEP_CLI_IMPORT_ERROR = None if _SMALLSTEP_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the smallstep/cli adapter"
)


_logger = logging.getLogger("oktimas.smallstep_cli")


def is_smallstep_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SMALLSTEP_CLI_AVAILABLE


def smallstep_cli_memory_add(text: str, namespace: str = "smallstep_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the smallstep/cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def smallstep_cli_memory_search(query: str, namespace: str = "smallstep_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for smallstep/cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def smallstep_cli_get_info() -> dict:
    """Return smallstep/cli integration info for discovery/registry."""
    return {
        "name": "smallstep/cli",
        "repo": "https://github.com/smallstep/cli",
        "license": "unverified",
        "kind": "adapter",
        "available": _SMALLSTEP_CLI_AVAILABLE,
        "load_error": _SMALLSTEP_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_smallstep_cli_available",
            "smallstep_cli_memory_add",
            "smallstep_cli_memory_search",
        ],
    }


__all__ = [
    "is_smallstep_cli_available",
    "smallstep_cli_memory_add",
    "smallstep_cli_memory_search",
    "smallstep_cli_get_info",
]

if _SMALLSTEP_CLI_AVAILABLE:
    _logger.info("smallstep/cli adapter configured")
else:
    _logger.debug("smallstep/cli adapter not configured")
