"""MetaGPT integration for OKTIMAS.

Provides select MetaGPT capabilities integrated into the OKTIMAS framework.
MetaGPT simulates a software company with different roles working together.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# MetaGPT integration - only load if available
_METAGPT_AVAILABLE = False

try:
    import metagpt  # metagpt
    _METAGPT_AVAILABLE = True
except Exception:
    _METAGPT_AVAILABLE = False

_logger = logging.getLogger("oktimas.metagpt")


def is_metagpt_available() -> bool:
    """Check if MetaGPT is available in the current environment."""
    return _METAGPT_AVAILABLE


def create_software_company(role_assignment, **kwargs):
    """Create a MetaGPT software company integrated with OKTIMAS."""
    if not _METAGPT_AVAILABLE:
        return None
    
    try:
        from metagpt.software_engineering import SoftwareCompany
        
        company = SoftwareCompany(
            role_assignment=role_assignment,
            **kwargs
        )
        
        return company
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.metagpt")
        _logger.error(f"Error creating MetaGPT company: {e}")
        return None


def metagpt_memory_add(text: str, namespace: str = "metagpt") -> str:
    """Add memory using MetaGPT format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metagpt_memory_search(query: str, namespace: str = "metagpt", k: int = 3) -> list:
    """Search memory using MetaGPT query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metagpt_get_info() -> dict:
    """Return MetaGPT integration info for discovery/registry."""
    return {
        "name": "MetaGPT",
        "repo": "https://github.com/FoundationAgents/MetaGPT",
        "license": "MIT",
        "available": _METAGPT_AVAILABLE,
        "capabilities": [
            "is_metagpt_available",
            "create_software_company",
            "metagpt_memory_add",
            "metagpt_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_metagpt_available",
    "metagpt_get_info",
    "create_software_company",
    "metagpt_memory_add",
    "metagpt_memory_search",
]

# Log integration status
if _METAGPT_AVAILABLE:
    _logger.info("MetaGPT integration loaded successfully")
else:
    pass  # no-op fallback
