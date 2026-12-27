"""AutodeskAILab/Fusion360GalleryDataset integration for OKTIMAS.

AutodeskAILab/Fusion360GalleryDataset (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AutodeskAILab/Fusion360GalleryDataset

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTODESKAILAB_FUSION360GALLERYDATASET_URL',)
_AUTODESKAILAB_FUSION360GALLERYDATASET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTODESKAILAB_FUSION360GALLERYDATASET_ENDPOINT = _val
        break
_AUTODESKAILAB_FUSION360GALLERYDATASET_AVAILABLE = bool(_AUTODESKAILAB_FUSION360GALLERYDATASET_ENDPOINT)
_AUTODESKAILAB_FUSION360GALLERYDATASET_IMPORT_ERROR = None if _AUTODESKAILAB_FUSION360GALLERYDATASET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutodeskAILab/Fusion360GalleryDataset adapter"
)


_logger = logging.getLogger("oktimas.autodeskailab_fusion360gallerydataset")


def is_autodeskailab_fusion360gallerydataset_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTODESKAILAB_FUSION360GALLERYDATASET_AVAILABLE


def autodeskailab_fusion360gallerydataset_memory_add(text: str, namespace: str = "autodeskailab_fusion360gallerydataset") -> str:
    """Store a note in the OKTIMAS memory layer under the AutodeskAILab/Fusion360GalleryDataset namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autodeskailab_fusion360gallerydataset_memory_search(query: str, namespace: str = "autodeskailab_fusion360gallerydataset", k: int = 3) -> list:
    """Search OKTIMAS memory for AutodeskAILab/Fusion360GalleryDataset notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autodeskailab_fusion360gallerydataset_get_info() -> dict:
    """Return AutodeskAILab/Fusion360GalleryDataset integration info for discovery/registry."""
    return {
        "name": "AutodeskAILab/Fusion360GalleryDataset",
        "repo": "https://github.com/AutodeskAILab/Fusion360GalleryDataset",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTODESKAILAB_FUSION360GALLERYDATASET_AVAILABLE,
        "load_error": _AUTODESKAILAB_FUSION360GALLERYDATASET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autodeskailab_fusion360gallerydataset_available",
            "autodeskailab_fusion360gallerydataset_memory_add",
            "autodeskailab_fusion360gallerydataset_memory_search",
        ],
    }


__all__ = [
    "is_autodeskailab_fusion360gallerydataset_available",
    "autodeskailab_fusion360gallerydataset_memory_add",
    "autodeskailab_fusion360gallerydataset_memory_search",
    "autodeskailab_fusion360gallerydataset_get_info",
]

if _AUTODESKAILAB_FUSION360GALLERYDATASET_AVAILABLE:
    _logger.info("AutodeskAILab/Fusion360GalleryDataset adapter configured")
else:
    _logger.debug("AutodeskAILab/Fusion360GalleryDataset adapter not configured")
