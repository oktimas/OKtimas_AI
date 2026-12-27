"""ani-cli integration for OKTIMAS.

ani-cli (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pystardust/ani-cli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANI_CLI_URL',)
_ANI_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANI_CLI_ENDPOINT = _val
        break
_ANI_CLI_AVAILABLE = bool(_ANI_CLI_ENDPOINT)
_ANI_CLI_IMPORT_ERROR = None if _ANI_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ani-cli adapter"
)


_logger = logging.getLogger("oktimas.ani_cli")


def is_ani_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANI_CLI_AVAILABLE


def ani_cli_memory_add(text: str, namespace: str = "ani_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the ani-cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ani_cli_memory_search(query: str, namespace: str = "ani_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for ani-cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ani_cli_get_info() -> dict:
    """Return ani-cli integration info for discovery/registry."""
    return {
        "name": "ani-cli",
        "repo": "https://github.com/pystardust/ani-cli",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANI_CLI_AVAILABLE,
        "load_error": _ANI_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ani_cli_available",
            "ani_cli_memory_add",
            "ani_cli_memory_search",
        ],
    }


__all__ = [
    "is_ani_cli_available",
    "ani_cli_memory_add",
    "ani_cli_memory_search",
    "ani_cli_get_info",
]

if _ANI_CLI_AVAILABLE:
    _logger.info("ani-cli adapter configured")
else:
    _logger.debug("ani-cli adapter not configured")
