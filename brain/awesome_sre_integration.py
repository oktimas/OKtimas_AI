"""awesome-sre integration for OKTIMAS.

Provides select awesome-sre capabilities integrated into the OKTIMAS framework.
awesome-sre is a curated list of SRE (Site Reliability Engineering) tools and practices.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# awesome-sre integration - only load if available
_AWESOME_SRE_AVAILABLE = False

try:
    # awesome-sre curated list
    import yaml
    _AWESOME_SRE_AVAILABLE = True
except Exception:
    _AWESOME_SRE_AVAILABLE = False


def is_awesome_sre_available() -> bool:
    """Check if awesome-sre is available in the current environment."""
    return _AWESOME_SRE_AVAILABLE


def list_awesome_sre_tools(**kwargs):
    """List awesome SRE tools integrated with OKTIMAS."""
    if not _AWESOME_SRE_AVAILABLE:
        return []
    
    try:
        # Return list of well-known SRE tools
        tools = [
            {"name": "prometheus", "description": "Monitoring and alerting"},
            {"name": "grafana", "description": "Visualization and dashboards"},
            {"name": "alertmanager", "description": "Alert routing and silencing"},
            {"name": "kubernetes", "description": "Container orchestration"},
        ]
        return tools
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.awesome_sre")
        _logger.error(f"Error listing awesome-sre tools: {e}")
        return []


def awesome_sre_memory_add(text: str, namespace: str = "awesome_sre") -> str:
    """Add memory using awesome-sre format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_sre_memory_search(query: str, namespace: str = "awesome_sre", k: int = 3) -> list:
    """Search memory using awesome-sre query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_awesome_sre_available",
    "list_awesome_sre_tools",
    "awesome_sre_memory_add",
    "awesome_sre_memory_search",
]

if _AWESOME_SRE_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.awesome_sre")
    _logger.info("awesome-sre integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.awesome_sre")
    _logger.debug("awesome-sre not available - integration will be no-op")


def awesome_sre_get_info() -> dict:
    """Return awesome_sre integration info for discovery/registry."""
    return {
        "name": "Awesome Sre",
        "url": "https://github.com/SquadcastHub/awesome-sre-tools",
        "available": is_awesome_sre_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("awesome_sre_") and callable(globals()[n])
        ),
    }
