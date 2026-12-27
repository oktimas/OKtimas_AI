"""nbgrader — notebook grading contract (repo #600).

Upstream: https://github.com/jupyter/nbgrader (BSD-3-Clause, verified via GitHub
API 2026-12-10). Independent implementation of the nbgrader notebook metadata
contract; no upstream code is copied.

Ops (offline, deterministic)
    parse_notebook(payload)      .ipynb JSON -> graded cells + totals
    validate(notebook)           unique grade_id + points checks
    info()

Safety
    * Fully offline; no Jupyter needed (plain JSON parsing).
    * Input caps (10 MB, 1,000 cells); errors -> {"ok": False}.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/jupyter/nbgrader"
LICENSE = "BSD-3-Clause"
LICENSE_VERIFIED = "GitHub API license.spdx_id == BSD-3-Clause (2026-12-10)"
MAX_TEXT = 10_000_000
MAX_CELLS = 1_000


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_notebook(payload: Any) -> Dict[str, Any]:
    """Parse nbgrader metadata from a notebook JSON (offline)."""
    if isinstance(payload, str):
        if len(payload) > MAX_TEXT:
            return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if not isinstance(data, dict):
        return {"ok": False, "error": "notebook must be an object"}
    cells = data.get("cells")
    if not isinstance(cells, list):
        return {"ok": False, "error": "notebook has no cells list"}
    graded: List[Dict[str, Any]] = []
    total = 0.0
    for index, cell in enumerate(cells[:MAX_CELLS]):
        if not isinstance(cell, dict):
            continue
        meta = cell.get("metadata") if isinstance(cell.get("metadata"), dict) else {}
        nb = meta.get("nbgrader") if isinstance(meta.get("nbgrader"), dict) else None
        if not nb:
            continue
        try:
            points = float(nb.get("points") or 0)
        except Exception:
            points = 0.0
        graded.append({
            "cell_index": index,
            "cell_type": _text(cell.get("cell_type"), 40),
            "grade_id": _text(nb.get("grade_id"), 120),
            "points": round(points, 3),
            "solution": bool(nb.get("solution")),
            "locked": bool(nb.get("locked")),
            "task": bool(nb.get("task")),
        })
        total += points
    return {"ok": True, "cells": len(graded), "total_points": round(total, 3),
            "graded_cells": graded}


def validate(notebook: Any) -> Dict[str, Any]:
    """Validate grade_id uniqueness / presence (offline)."""
    parsed = notebook if isinstance(notebook, dict) and notebook.get("ok") else parse_notebook(notebook)
    if not parsed.get("ok"):
        return parsed
    problems: List[str] = []
    seen: Dict[str, int] = {}
    for cell in parsed["graded_cells"]:
        gid = cell["grade_id"]
        if not gid:
            problems.append(f"cell {cell['cell_index']} missing grade_id")
            continue
        if gid in seen:
            problems.append(f"duplicate grade_id: {gid}")
        seen[gid] = seen.get(gid, 0) + 1
        if cell["points"] < 0:
            problems.append(f"negative points on {gid}")
        if cell["solution"] and cell["locked"]:
            problems.append(f"cell {gid} is both solution and locked")
    return {"ok": not problems, "problems": problems,
            "cells": parsed["cells"], "total_points": parsed["total_points"]}


def info() -> Dict[str, Any]:
    return {
        "number": 600,
        "name": "nbgrader",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_notebook", "validate", "info"],
        "native_tools": ["nbgrader_parse", "nbgrader_validate", "nbgrader_info"],
        "limits": {"max_cells": MAX_CELLS},
        "note": "independent notebook-metadata contract implementation",
    }


def tool_parse(payload: Any) -> Dict[str, Any]:
    return parse_notebook(payload)


def tool_validate(notebook: Any) -> Dict[str, Any]:
    return validate(notebook)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_notebook", "validate", "info",
           "tool_parse", "tool_validate", "tool_info"]
