"""Label Studio integration for OKTIMAS.

Label Studio (Apache-2.0) [B335] — optional Python package bridge with OKTIMAS memory.
https://github.com/HumanSignal/label-studio

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LABEL_STUDIO_AVAILABLE = False
_LABEL_STUDIO_IMPORT_ERROR = None
try:
    import label_studio  # type: ignore
    _LABEL_STUDIO_AVAILABLE = True
    _LABEL_STUDIO_IMPORT_ERROR = None
except Exception as exc:
    _LABEL_STUDIO_AVAILABLE = False
    _LABEL_STUDIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.label_studio")
_ENV_REQUIRED = ('LABEL_STUDIO_URL',)


def is_label_studio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LABEL_STUDIO_AVAILABLE


def label_studio_memory_add(text: str, namespace: str = "label_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the Label Studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def label_studio_memory_search(query: str, namespace: str = "label_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for Label Studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def label_studio_get_info() -> dict:
    """Return Label Studio integration info for discovery/registry."""
    info = {
        "name": "Label Studio",
        "repo": "https://github.com/HumanSignal/label-studio",
        "license": "Apache-2.0",
        "package": "label-studio",
        "available": _LABEL_STUDIO_AVAILABLE,
        "load_error": _LABEL_STUDIO_IMPORT_ERROR,
        "capabilities": [
            "is_label_studio_available",
            "label_studio_memory_add",
            "label_studio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_label_studio_available",
    "label_studio_memory_add",
    "label_studio_memory_search",
    "label_studio_get_info",
]

if _LABEL_STUDIO_AVAILABLE:
    _logger.info("Label Studio integration loaded")
else:
    _logger.debug("Label Studio not available - no-op bridge")
