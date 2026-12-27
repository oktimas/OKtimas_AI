"""computer-science integration for OKTIMAS.

computer-science (unverified) [1326] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ossu/computer-science

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COMPUTER_SCIENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPUTER_SCIENCE_ENDPOINT = _val
        break
_COMPUTER_SCIENCE_AVAILABLE = bool(_COMPUTER_SCIENCE_ENDPOINT)
_COMPUTER_SCIENCE_IMPORT_ERROR = None if _COMPUTER_SCIENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the computer-science adapter"
)


_logger = logging.getLogger("oktimas.computer_science")


def is_computer_science_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPUTER_SCIENCE_AVAILABLE


def computer_science_memory_add(text: str, namespace: str = "computer_science") -> str:
    """Store a note in the OKTIMAS memory layer under the computer-science namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def computer_science_memory_search(query: str, namespace: str = "computer_science", k: int = 3) -> list:
    """Search OKTIMAS memory for computer-science notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def computer_science_get_info() -> dict:
    """Return computer-science integration info for discovery/registry."""
    return {
        "name": "computer-science",
        "repo": "https://github.com/ossu/computer-science",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMPUTER_SCIENCE_AVAILABLE,
        "load_error": _COMPUTER_SCIENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_computer_science_available",
            "computer_science_memory_add",
            "computer_science_memory_search",
        ],
    }


__all__ = [
    "is_computer_science_available",
    "computer_science_memory_add",
    "computer_science_memory_search",
    "computer_science_get_info",
]

if _COMPUTER_SCIENCE_AVAILABLE:
    _logger.info("computer-science adapter configured")
else:
    _logger.debug("computer-science adapter not configured")
