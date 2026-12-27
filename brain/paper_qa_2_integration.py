"""paper-qa integration for OKTIMAS.

paper-qa (Apache Software License) [1424] — optional Python package bridge with OKTIMAS memory.
https://github.com/Future-House/paper-qa

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PAPER_QA_2_AVAILABLE = False
_PAPER_QA_2_IMPORT_ERROR = None
try:
    import paper_qa  # type: ignore
    _PAPER_QA_2_AVAILABLE = True
    _PAPER_QA_2_IMPORT_ERROR = None
except BaseException as exc:
    _PAPER_QA_2_AVAILABLE = False
    _PAPER_QA_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.paper_qa_2")
_ENV_REQUIRED = ()


def is_paper_qa_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PAPER_QA_2_AVAILABLE


def paper_qa_2_memory_add(text: str, namespace: str = "paper_qa_2") -> str:
    """Store a note in the OKTIMAS memory layer under the paper-qa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paper_qa_2_memory_search(query: str, namespace: str = "paper_qa_2", k: int = 3) -> list:
    """Search OKTIMAS memory for paper-qa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paper_qa_2_get_info() -> dict:
    """Return paper-qa integration info for discovery/registry."""
    info = {
        "name": "paper-qa",
        "repo": "https://github.com/Future-House/paper-qa",
        "license": "Apache Software License",
        "package": "paper-qa",
        "available": _PAPER_QA_2_AVAILABLE,
        "load_error": _PAPER_QA_2_IMPORT_ERROR,
        "capabilities": [
            "is_paper_qa_2_available",
            "paper_qa_2_memory_add",
            "paper_qa_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_paper_qa_2_available",
    "paper_qa_2_memory_add",
    "paper_qa_2_memory_search",
    "paper_qa_2_get_info",
]

if _PAPER_QA_2_AVAILABLE:
    _logger.info("paper-qa integration loaded")
else:
    _logger.debug("paper-qa not available - no-op bridge")
