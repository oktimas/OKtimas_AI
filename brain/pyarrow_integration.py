"""Apache Arrow integration for OKTIMAS.

Apache Arrow (Apache-2.0) [B284] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/arrow

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

from brain.lazy_optional import OptionalModule

# pyarrow costs ~1.6s at import, so it is probed on first use, not at agent boot.
_PYARROW = OptionalModule("pyarrow")


_logger = logging.getLogger("oktimas.pyarrow")
_ENV_REQUIRED = ()


def is_pyarrow_available() -> bool:
    """Return True when the upstream package can be imported (probes once)."""
    return _PYARROW.available()


def pyarrow_memory_add(text: str, namespace: str = "pyarrow") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Arrow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyarrow_memory_search(query: str, namespace: str = "pyarrow", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Arrow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyarrow_get_info() -> dict:
    """Return Apache Arrow integration info for discovery/registry."""
    info = {
        "name": "Apache Arrow",
        "repo": "https://github.com/apache/arrow",
        "license": "Apache-2.0",
        "package": "pyarrow",
        "available": _PYARROW.available(),
        "load_error": _PYARROW.error,
        "capabilities": [
            "is_pyarrow_available",
            "pyarrow_memory_add",
            "pyarrow_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyarrow_available",
    "pyarrow_memory_add",
    "pyarrow_memory_search",
    "pyarrow_get_info",
]

# Never probe at import: boot must stay fast.
if _PYARROW.probed():
    _logger.debug("Apache Arrow bridge ready (already probed)")
else:
    _logger.debug("Apache Arrow deferred until first use")
