"""scikit-image integration for OKTIMAS.

scikit-image (BSD License) [930] — optional Python package bridge with OKTIMAS memory.
https://github.com/scikit-image/scikit-image

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCIKIT_IMAGE_AVAILABLE = False
_SCIKIT_IMAGE_IMPORT_ERROR = None
try:
    import skimage  # type: ignore
    _SCIKIT_IMAGE_AVAILABLE = True
    _SCIKIT_IMAGE_IMPORT_ERROR = None
except BaseException as exc:
    _SCIKIT_IMAGE_AVAILABLE = False
    _SCIKIT_IMAGE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scikit_image")
_ENV_REQUIRED = ()


def is_scikit_image_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCIKIT_IMAGE_AVAILABLE


def scikit_image_memory_add(text: str, namespace: str = "scikit_image") -> str:
    """Store a note in the OKTIMAS memory layer under the scikit-image namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scikit_image_memory_search(query: str, namespace: str = "scikit_image", k: int = 3) -> list:
    """Search OKTIMAS memory for scikit-image notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scikit_image_get_info() -> dict:
    """Return scikit-image integration info for discovery/registry."""
    info = {
        "name": "scikit-image",
        "repo": "https://github.com/scikit-image/scikit-image",
        "license": "BSD License",
        "package": "scikit-image",
        "available": _SCIKIT_IMAGE_AVAILABLE,
        "load_error": _SCIKIT_IMAGE_IMPORT_ERROR,
        "capabilities": [
            "is_scikit_image_available",
            "scikit_image_memory_add",
            "scikit_image_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scikit_image_available",
    "scikit_image_memory_add",
    "scikit_image_memory_search",
    "scikit_image_get_info",
]

if _SCIKIT_IMAGE_AVAILABLE:
    _logger.info("scikit-image integration loaded")
else:
    _logger.debug("scikit-image not available - no-op bridge")
