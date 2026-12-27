"""terraform integration for OKTIMAS.

terraform (unverified) [1395] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashicorp/terraform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TERRAFORM_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TERRAFORM_2_ENDPOINT = _val
        break
_TERRAFORM_2_AVAILABLE = bool(_TERRAFORM_2_ENDPOINT)
_TERRAFORM_2_IMPORT_ERROR = None if _TERRAFORM_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the terraform adapter"
)


_logger = logging.getLogger("oktimas.terraform_2")


def is_terraform_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TERRAFORM_2_AVAILABLE


def terraform_2_memory_add(text: str, namespace: str = "terraform_2") -> str:
    """Store a note in the OKTIMAS memory layer under the terraform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def terraform_2_memory_search(query: str, namespace: str = "terraform_2", k: int = 3) -> list:
    """Search OKTIMAS memory for terraform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def terraform_2_get_info() -> dict:
    """Return terraform integration info for discovery/registry."""
    return {
        "name": "terraform",
        "repo": "https://github.com/hashicorp/terraform",
        "license": "unverified",
        "kind": "adapter",
        "available": _TERRAFORM_2_AVAILABLE,
        "load_error": _TERRAFORM_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_terraform_2_available",
            "terraform_2_memory_add",
            "terraform_2_memory_search",
        ],
    }


__all__ = [
    "is_terraform_2_available",
    "terraform_2_memory_add",
    "terraform_2_memory_search",
    "terraform_2_get_info",
]

if _TERRAFORM_2_AVAILABLE:
    _logger.info("terraform adapter configured")
else:
    _logger.debug("terraform adapter not configured")
