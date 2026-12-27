"""AI4EPS/PhaseNet integration for OKTIMAS.

AI4EPS/PhaseNet (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AI4EPS/PhaseNet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI4EPS_PHASENET_URL',)
_AI4EPS_PHASENET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI4EPS_PHASENET_ENDPOINT = _val
        break
_AI4EPS_PHASENET_AVAILABLE = bool(_AI4EPS_PHASENET_ENDPOINT)
_AI4EPS_PHASENET_IMPORT_ERROR = None if _AI4EPS_PHASENET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI4EPS/PhaseNet adapter"
)


_logger = logging.getLogger("oktimas.ai4eps_phasenet")


def is_ai4eps_phasenet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI4EPS_PHASENET_AVAILABLE


def ai4eps_phasenet_memory_add(text: str, namespace: str = "ai4eps_phasenet") -> str:
    """Store a note in the OKTIMAS memory layer under the AI4EPS/PhaseNet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai4eps_phasenet_memory_search(query: str, namespace: str = "ai4eps_phasenet", k: int = 3) -> list:
    """Search OKTIMAS memory for AI4EPS/PhaseNet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai4eps_phasenet_get_info() -> dict:
    """Return AI4EPS/PhaseNet integration info for discovery/registry."""
    return {
        "name": "AI4EPS/PhaseNet",
        "repo": "https://github.com/AI4EPS/PhaseNet",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI4EPS_PHASENET_AVAILABLE,
        "load_error": _AI4EPS_PHASENET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai4eps_phasenet_available",
            "ai4eps_phasenet_memory_add",
            "ai4eps_phasenet_memory_search",
        ],
    }


__all__ = [
    "is_ai4eps_phasenet_available",
    "ai4eps_phasenet_memory_add",
    "ai4eps_phasenet_memory_search",
    "ai4eps_phasenet_get_info",
]

if _AI4EPS_PHASENET_AVAILABLE:
    _logger.info("AI4EPS/PhaseNet adapter configured")
else:
    _logger.debug("AI4EPS/PhaseNet adapter not configured")
