"""art integration for OKTIMAS.

art (MIT) [1493] — optional Python package bridge with OKTIMAS memory.
https://github.com/Trusted-AI/adversarial-robustness-toolbox

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ADVERSARIAL_ROBUSTNESS_TOOLBOX_AVAILABLE = False
_ADVERSARIAL_ROBUSTNESS_TOOLBOX_IMPORT_ERROR = None
try:
    import adversarial_robustness_toolbox  # type: ignore
    _ADVERSARIAL_ROBUSTNESS_TOOLBOX_AVAILABLE = True
    _ADVERSARIAL_ROBUSTNESS_TOOLBOX_IMPORT_ERROR = None
except BaseException as exc:
    _ADVERSARIAL_ROBUSTNESS_TOOLBOX_AVAILABLE = False
    _ADVERSARIAL_ROBUSTNESS_TOOLBOX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.adversarial_robustness_toolbox")
_ENV_REQUIRED = ()


def is_adversarial_robustness_toolbox_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ADVERSARIAL_ROBUSTNESS_TOOLBOX_AVAILABLE


def adversarial_robustness_toolbox_memory_add(text: str, namespace: str = "adversarial_robustness_toolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the art namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adversarial_robustness_toolbox_memory_search(query: str, namespace: str = "adversarial_robustness_toolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for art notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adversarial_robustness_toolbox_get_info() -> dict:
    """Return art integration info for discovery/registry."""
    info = {
        "name": "art",
        "repo": "https://github.com/Trusted-AI/adversarial-robustness-toolbox",
        "license": "MIT",
        "package": "adversarial-robustness-toolbox",
        "available": _ADVERSARIAL_ROBUSTNESS_TOOLBOX_AVAILABLE,
        "load_error": _ADVERSARIAL_ROBUSTNESS_TOOLBOX_IMPORT_ERROR,
        "capabilities": [
            "is_adversarial_robustness_toolbox_available",
            "adversarial_robustness_toolbox_memory_add",
            "adversarial_robustness_toolbox_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_adversarial_robustness_toolbox_available",
    "adversarial_robustness_toolbox_memory_add",
    "adversarial_robustness_toolbox_memory_search",
    "adversarial_robustness_toolbox_get_info",
]

if _ADVERSARIAL_ROBUSTNESS_TOOLBOX_AVAILABLE:
    _logger.info("art integration loaded")
else:
    _logger.debug("art not available - no-op bridge")
