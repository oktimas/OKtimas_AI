"""Diffusion Policy integration for OKTIMAS.

Visuomotor diffusion policies.
https://github.com/real-stanford/diffusion_policy

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIFFUSION_POLICY_DIR',)
_DIFFUSION_POLICY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIFFUSION_POLICY_ENDPOINT = _val
        break
_DIFFUSION_POLICY_AVAILABLE = bool(_DIFFUSION_POLICY_ENDPOINT)
_DIFFUSION_POLICY_IMPORT_ERROR = None if _DIFFUSION_POLICY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Diffusion Policy adapter"
)


_logger = logging.getLogger("oktimas.diffusion_policy")


def is_diffusion_policy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIFFUSION_POLICY_AVAILABLE


def diffusion_policy_memory_add(text: str, namespace: str = "diffusion_policy") -> str:
    """Store a note in the OKTIMAS memory layer under the Diffusion Policy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def diffusion_policy_memory_search(query: str, namespace: str = "diffusion_policy", k: int = 3) -> list:
    """Search OKTIMAS memory for Diffusion Policy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def diffusion_policy_get_info() -> dict:
    """Return Diffusion Policy integration info for discovery/registry."""
    return {
        "name": "Diffusion Policy",
        "repo": "https://github.com/real-stanford/diffusion_policy",
        "license": "MIT",
        "kind": "adapter",
        "available": _DIFFUSION_POLICY_AVAILABLE,
        "load_error": _DIFFUSION_POLICY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_diffusion_policy_available",
            "diffusion_policy_memory_add",
            "diffusion_policy_memory_search",
        ],
    }


__all__ = [
    "is_diffusion_policy_available",
    "diffusion_policy_memory_add",
    "diffusion_policy_memory_search",
    "diffusion_policy_get_info",
]

if _DIFFUSION_POLICY_AVAILABLE:
    _logger.info("Diffusion Policy adapter configured")
else:
    _logger.debug("Diffusion Policy adapter not configured")
