"""awesome-aws integration for OKTIMAS.

awesome-aws (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/donnemartin/awesome-aws

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_AWS_URL',)
_AWESOME_AWS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_AWS_ENDPOINT = _val
        break
_AWESOME_AWS_AVAILABLE = bool(_AWESOME_AWS_ENDPOINT)
_AWESOME_AWS_IMPORT_ERROR = None if _AWESOME_AWS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-aws adapter"
)


_logger = logging.getLogger("oktimas.awesome_aws")


def is_awesome_aws_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_AWS_AVAILABLE


def awesome_aws_memory_add(text: str, namespace: str = "awesome_aws") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-aws namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_aws_memory_search(query: str, namespace: str = "awesome_aws", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-aws notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_aws_get_info() -> dict:
    """Return awesome-aws integration info for discovery/registry."""
    return {
        "name": "awesome-aws",
        "repo": "https://github.com/donnemartin/awesome-aws",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_AWS_AVAILABLE,
        "load_error": _AWESOME_AWS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_aws_available",
            "awesome_aws_memory_add",
            "awesome_aws_memory_search",
        ],
    }


__all__ = [
    "is_awesome_aws_available",
    "awesome_aws_memory_add",
    "awesome_aws_memory_search",
    "awesome_aws_get_info",
]

if _AWESOME_AWS_AVAILABLE:
    _logger.info("awesome-aws adapter configured")
else:
    _logger.debug("awesome-aws adapter not configured")
