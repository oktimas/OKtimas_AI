"""vanvalenlab/deepcell-tf integration for OKTIMAS.

vanvalenlab/deepcell-tf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vanvalenlab/deepcell-tf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VANVALENLAB_DEEPCELL_TF_URL',)
_VANVALENLAB_DEEPCELL_TF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VANVALENLAB_DEEPCELL_TF_ENDPOINT = _val
        break
_VANVALENLAB_DEEPCELL_TF_AVAILABLE = bool(_VANVALENLAB_DEEPCELL_TF_ENDPOINT)
_VANVALENLAB_DEEPCELL_TF_IMPORT_ERROR = None if _VANVALENLAB_DEEPCELL_TF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vanvalenlab/deepcell-tf adapter"
)


_logger = logging.getLogger("oktimas.vanvalenlab_deepcell_tf")


def is_vanvalenlab_deepcell_tf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VANVALENLAB_DEEPCELL_TF_AVAILABLE


def vanvalenlab_deepcell_tf_memory_add(text: str, namespace: str = "vanvalenlab_deepcell_tf") -> str:
    """Store a note in the OKTIMAS memory layer under the vanvalenlab/deepcell-tf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vanvalenlab_deepcell_tf_memory_search(query: str, namespace: str = "vanvalenlab_deepcell_tf", k: int = 3) -> list:
    """Search OKTIMAS memory for vanvalenlab/deepcell-tf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vanvalenlab_deepcell_tf_get_info() -> dict:
    """Return vanvalenlab/deepcell-tf integration info for discovery/registry."""
    return {
        "name": "vanvalenlab/deepcell-tf",
        "repo": "https://github.com/vanvalenlab/deepcell-tf",
        "license": "unverified",
        "kind": "adapter",
        "available": _VANVALENLAB_DEEPCELL_TF_AVAILABLE,
        "load_error": _VANVALENLAB_DEEPCELL_TF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vanvalenlab_deepcell_tf_available",
            "vanvalenlab_deepcell_tf_memory_add",
            "vanvalenlab_deepcell_tf_memory_search",
        ],
    }


__all__ = [
    "is_vanvalenlab_deepcell_tf_available",
    "vanvalenlab_deepcell_tf_memory_add",
    "vanvalenlab_deepcell_tf_memory_search",
    "vanvalenlab_deepcell_tf_get_info",
]

if _VANVALENLAB_DEEPCELL_TF_AVAILABLE:
    _logger.info("vanvalenlab/deepcell-tf adapter configured")
else:
    _logger.debug("vanvalenlab/deepcell-tf adapter not configured")
