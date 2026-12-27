"""data-science-ipython-notebooks integration for OKTIMAS.

data-science-ipython-notebooks (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/donnemartin/data-science-ipython-notebooks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATA_SCIENCE_IPYTHON_NOTEBOOKS_URL',)
_DATA_SCIENCE_IPYTHON_NOTEBOOKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATA_SCIENCE_IPYTHON_NOTEBOOKS_ENDPOINT = _val
        break
_DATA_SCIENCE_IPYTHON_NOTEBOOKS_AVAILABLE = bool(_DATA_SCIENCE_IPYTHON_NOTEBOOKS_ENDPOINT)
_DATA_SCIENCE_IPYTHON_NOTEBOOKS_IMPORT_ERROR = None if _DATA_SCIENCE_IPYTHON_NOTEBOOKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the data-science-ipython-notebooks adapter"
)


_logger = logging.getLogger("oktimas.data_science_ipython_notebooks")


def is_data_science_ipython_notebooks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATA_SCIENCE_IPYTHON_NOTEBOOKS_AVAILABLE


def data_science_ipython_notebooks_memory_add(text: str, namespace: str = "data_science_ipython_notebooks") -> str:
    """Store a note in the OKTIMAS memory layer under the data-science-ipython-notebooks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def data_science_ipython_notebooks_memory_search(query: str, namespace: str = "data_science_ipython_notebooks", k: int = 3) -> list:
    """Search OKTIMAS memory for data-science-ipython-notebooks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def data_science_ipython_notebooks_get_info() -> dict:
    """Return data-science-ipython-notebooks integration info for discovery/registry."""
    return {
        "name": "data-science-ipython-notebooks",
        "repo": "https://github.com/donnemartin/data-science-ipython-notebooks",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATA_SCIENCE_IPYTHON_NOTEBOOKS_AVAILABLE,
        "load_error": _DATA_SCIENCE_IPYTHON_NOTEBOOKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_data_science_ipython_notebooks_available",
            "data_science_ipython_notebooks_memory_add",
            "data_science_ipython_notebooks_memory_search",
        ],
    }


__all__ = [
    "is_data_science_ipython_notebooks_available",
    "data_science_ipython_notebooks_memory_add",
    "data_science_ipython_notebooks_memory_search",
    "data_science_ipython_notebooks_get_info",
]

if _DATA_SCIENCE_IPYTHON_NOTEBOOKS_AVAILABLE:
    _logger.info("data-science-ipython-notebooks adapter configured")
else:
    _logger.debug("data-science-ipython-notebooks adapter not configured")
