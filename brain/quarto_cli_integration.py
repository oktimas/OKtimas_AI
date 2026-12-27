"""quarto-cli integration for OKTIMAS.

quarto-cli (MIT License) [1353] — optional Python package bridge with OKTIMAS memory.
https://github.com/quarto-dev/quarto-cli

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_QUARTO_CLI_AVAILABLE = False
_QUARTO_CLI_IMPORT_ERROR = None
try:
    import quarto_cli  # type: ignore
    _QUARTO_CLI_AVAILABLE = True
    _QUARTO_CLI_IMPORT_ERROR = None
except BaseException as exc:
    _QUARTO_CLI_AVAILABLE = False
    _QUARTO_CLI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.quarto_cli")
_ENV_REQUIRED = ()


def is_quarto_cli_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _QUARTO_CLI_AVAILABLE


def quarto_cli_memory_add(text: str, namespace: str = "quarto_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the quarto-cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quarto_cli_memory_search(query: str, namespace: str = "quarto_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for quarto-cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quarto_cli_get_info() -> dict:
    """Return quarto-cli integration info for discovery/registry."""
    info = {
        "name": "quarto-cli",
        "repo": "https://github.com/quarto-dev/quarto-cli",
        "license": "MIT License",
        "package": "quarto-cli",
        "available": _QUARTO_CLI_AVAILABLE,
        "load_error": _QUARTO_CLI_IMPORT_ERROR,
        "capabilities": [
            "is_quarto_cli_available",
            "quarto_cli_memory_add",
            "quarto_cli_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_quarto_cli_available",
    "quarto_cli_memory_add",
    "quarto_cli_memory_search",
    "quarto_cli_get_info",
]

if _QUARTO_CLI_AVAILABLE:
    _logger.info("quarto-cli integration loaded")
else:
    _logger.debug("quarto-cli not available - no-op bridge")
