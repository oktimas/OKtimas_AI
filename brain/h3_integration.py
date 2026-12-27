"""H3 — hexagonal geospatial indexing, native OKTIMAS integration (repo #576).

Upstream: https://github.com/uber/h3
License: **Apache-2.0** (verified via GitHub API 2026-12-06). Source is NOT
vendored; installed PyPI package ``h3==4.5.1`` is wrapped in real H3 ops.

Ye file pehle sirf memory-bridge thi (purani wave). Ab isi file ko extend kiya
gaya hai — duplicate module nahi banaya — taake memory helpers bhi chalti
rahen aur asli hex-grid capability bhi mil jaye.

Ops (offline, deterministic)
    cell_from_latlng(lat, lng, res)   lat/lng -> H3 cell
    cell_center(cell)                 cell -> (lat, lng)
    neighbors(cell, k)                grid_disk ring
    boundary(cell)                    polygon vertices
    compact(cells)                    compact cell set
    area_km2(cell)                    cell area
    validate_cell(cell)               shape/resolution check
    info()                            metadata (number 576, Apache-2.0)
"""

from __future__ import annotations

import logging
import os
import re
from typing import Any, Dict, Iterable, List, Optional

REPO = "https://github.com/uber/h3"
PACKAGE = "h3"
PINNED_VERSION = "4.5.1"
LICENSE = "Apache-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == Apache-2.0 (2026-12-06)"
MAX_CELLS = 5000

_H3_AVAILABLE = False
_H3_IMPORT_ERROR: Optional[str] = None
_INSTALLED_VERSION = ""
try:
    import h3  # type: ignore

    _H3_AVAILABLE = True
    try:
        from importlib import metadata as _md

        _INSTALLED_VERSION = _md.version("h3")
    except Exception:
        _INSTALLED_VERSION = getattr(h3, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    h3 = None  # type: ignore
    _H3_AVAILABLE = False
    _H3_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

_logger = logging.getLogger("oktimas.h3")
_ENV_REQUIRED = ()

_CELL_RE = re.compile(r"^[0-9a-fA-F]{15,16}$")


# --------------------------------------------------------------------------- #
# memory bridge (purani capability — waise hi chalti rahegi)
# --------------------------------------------------------------------------- #
def is_h3_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _H3_AVAILABLE


def h3_memory_add(text: str, namespace: str = "h3") -> str:
    """Store a note in the OKTIMAS memory layer under the H3 namespace."""
    from brain import memory_layer as ml

    return ml.mem_add(text, ns=namespace)


def h3_memory_search(query: str, namespace: str = "h3", k: int = 3) -> list:
    """Search OKTIMAS memory for H3 notes."""
    from brain import memory_layer as ml

    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# --------------------------------------------------------------------------- #
# real H3 ops
# --------------------------------------------------------------------------- #
def _num(value: Any, name: str) -> float:
    try:
        return float(value)
    except Exception as exc:
        raise ValueError(f"{name} must be a number") from exc


def validate_cell(cell: Any) -> Dict[str, Any]:
    """Validate an H3 cell string (offline)."""
    text = "" if cell is None else str(cell).strip().lower()
    if not text:
        return {"ok": False, "error": "cell is required"}
    if not _CELL_RE.match(text):
        return {"ok": False, "error": "cell must be a 15-16 char hex H3 index", "cell": text}
    if not _H3_AVAILABLE:
        return {"ok": False, "available": False,
                "error": f"h3 package not installed ({_H3_IMPORT_ERROR})"}
    try:
        if not h3.is_valid_cell(text):
            return {"ok": False, "error": "invalid H3 cell", "cell": text}
        return {"ok": True, "cell": text, "resolution": h3.get_resolution(text)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def cell_from_latlng(lat: Any, lng: Any, res: int = 9) -> Dict[str, Any]:
    """Convert lat/lng to an H3 cell at the given resolution (offline)."""
    if not _H3_AVAILABLE:
        return {"ok": False, "available": False,
                "error": f"h3 package not installed ({_H3_IMPORT_ERROR})"}
    try:
        latitude, longitude = _num(lat, "lat"), _num(lng, "lng")
        if not (-90 <= latitude <= 90):
            return {"ok": False, "error": "lat must be within -90..90"}
        if not (-180 <= longitude <= 180):
            return {"ok": False, "error": "lng must be within -180..180"}
        resolution = max(0, min(int(res or 9), 15))
        cell = h3.latlng_to_cell(latitude, longitude, resolution)
        return {"ok": True, "cell": cell, "resolution": resolution}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def cell_center(cell: Any) -> Dict[str, Any]:
    """Return the center lat/lng of an H3 cell (offline)."""
    check = validate_cell(cell)
    if not check["ok"]:
        return check
    try:
        lat, lng = h3.cell_to_latlng(check["cell"])
        return {"ok": True, "cell": check["cell"], "lat": round(lat, 6),
                "lng": round(lng, 6), "resolution": check["resolution"]}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def neighbors(cell: Any, k: int = 1) -> Dict[str, Any]:
    """Return grid_disk cells around a cell (k=0 -> self only)."""
    check = validate_cell(cell)
    if not check["ok"]:
        return check
    try:
        ring = max(0, min(int(k or 0), 10))
        cells = sorted(h3.grid_disk(check["cell"], ring))
        return {"ok": True, "cell": check["cell"], "k": ring,
                "count": len(cells), "cells": cells}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def boundary(cell: Any) -> Dict[str, Any]:
    """Return the polygon boundary of a cell as [lat, lng] pairs (offline)."""
    check = validate_cell(cell)
    if not check["ok"]:
        return check
    try:
        points = [[round(lat, 6), round(lng, 6)] for lat, lng in h3.cell_to_boundary(check["cell"])]
        return {"ok": True, "cell": check["cell"], "vertices": points}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def compact(cells: Iterable[Any]) -> Dict[str, Any]:
    """Compact a set of H3 cells into the smallest equivalent set (offline)."""
    if not _H3_AVAILABLE:
        return {"ok": False, "available": False,
                "error": f"h3 package not installed ({_H3_IMPORT_ERROR})"}
    try:
        clean: List[str] = []
        for raw in cells or []:
            check = validate_cell(raw)
            if not check["ok"]:
                return check
            clean.append(check["cell"])
            if len(clean) > MAX_CELLS:
                return {"ok": False, "error": f"too many cells (> {MAX_CELLS})"}
        compacted = sorted(h3.compact_cells(set(clean)))
        return {"ok": True, "input": len(clean), "count": len(compacted), "cells": compacted}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def area_km2(cell: Any) -> Dict[str, Any]:
    """Return cell area in square kilometres (offline)."""
    check = validate_cell(cell)
    if not check["ok"]:
        return check
    try:
        return {"ok": True, "cell": check["cell"],
                "area_km2": round(h3.cell_area(check["cell"], unit="km^2"), 6)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    """Metadata for discovery/registry (honest: real ops + memory bridge)."""
    payload: Dict[str, Any] = {
        "number": 576,
        "name": "H3",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": _INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": _H3_AVAILABLE,
        "load_error": _H3_IMPORT_ERROR,
        "offline": True,
        "ops": ["cell_from_latlng", "cell_center", "neighbors", "boundary",
                "compact", "area_km2", "validate_cell", "info",
                "h3_memory_add", "h3_memory_search"],
        "native_tools": ["h3_cell", "h3_center", "h3_neighbors", "h3_compact", "h3_info"],
        "limits": {"max_cells": MAX_CELLS},
    }
    if _ENV_REQUIRED:
        payload["env_required"] = list(_ENV_REQUIRED)
        payload["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return payload


def h3_get_info() -> dict:
    """Backwards-compatible alias used by older registry entries."""
    return info()


# --------------------------------------------------------------------------- #
# tool adapters (registry contract: never raise)
# --------------------------------------------------------------------------- #
def tool_cell(lat: Any, lng: Any, res: int = 9) -> Dict[str, Any]:
    return cell_from_latlng(lat, lng, res)


def tool_center(cell: Any) -> Dict[str, Any]:
    return cell_center(cell)


def tool_neighbors(cell: Any, k: int = 1) -> Dict[str, Any]:
    return neighbors(cell, k)


def tool_compact(cells: Any) -> Dict[str, Any]:
    return compact(cells)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = [
    "REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "is_h3_available",
    "h3_memory_add", "h3_memory_search", "h3_get_info",
    "validate_cell", "cell_from_latlng", "cell_center", "neighbors",
    "boundary", "compact", "area_km2", "info",
    "tool_cell", "tool_center", "tool_neighbors", "tool_compact", "tool_info",
]

if _H3_AVAILABLE:
    _logger.info("H3 integration loaded (real ops)")
else:
    _logger.debug("H3 not available - memory bridge only")
