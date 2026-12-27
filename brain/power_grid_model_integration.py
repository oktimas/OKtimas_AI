"""Power Grid Model — distribution load flow, native OKTIMAS integration (repo #293).

Upstream: https://github.com/PowerGridModel/power-grid-model
License: **MPL-2.0** (verified via GitHub API 2026-12-10). Source is NOT vendored;
installed package ``power-grid-model==1.13.255`` is wrapped in OKTIMAS-native ops.

Ops (offline, real physics)
    load_flow(nodes, lines, source, loads)   real power-flow calculation
    info()

Input contract (JSON-friendly, bounded)
    nodes:  [{"id": 1, "u_rated": 10500}, ...]
    lines:  [{"id": 4, "from_node": 1, "to_node": 2,
              "r1": 0.25, "x1": 0.2, "c1": 1e-05, "tan1": 0.0}, ...]
    source: {"node": 1, "u_ref": 1.0}
    loads:  [{"node": 3, "p": 1000000, "q": 200000}, ...]  (W / var, const power)

Safety
    * Fully offline; numpy-backed C++ solver.
    * Caps: nodes <= 200, lines <= 400, loads <= 200.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/PowerGridModel/power-grid-model"
PACKAGE = "power-grid-model"
PINNED_VERSION = "1.13.255"
LICENSE = "MPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MPL-2.0 (2026-12-10)"
MAX_NODES = 200
MAX_LINES = 400
MAX_LOADS = 200

try:  # optional dependency
    import power_grid_model as _pgm  # type: ignore
    from power_grid_model import LoadGenType, PowerGridModel, initialize_array  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("power-grid-model")
    except Exception:
        INSTALLED_VERSION = getattr(_pgm, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    PowerGridModel = initialize_array = LoadGenType = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _num(value: Any, name: str, low: float, high: float) -> float:
    try:
        v = float(value)
    except Exception as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not low <= v <= high:
        raise ValueError(f"{name} must be within {low}..{high}")
    return v


def _int(value: Any, name: str) -> int:
    try:
        return int(value)
    except Exception as exc:
        raise ValueError(f"{name} must be an integer") from exc


def load_flow(nodes: Any, lines: Any, source: Any, loads: Any) -> Dict[str, Any]:
    """Run a real AC power flow on a small radial network (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"power-grid-model not installed ({LOAD_ERROR})"}
    try:
        if not isinstance(nodes, list) or not nodes:
            return {"ok": False, "error": "nodes must be a non-empty list"}
        if len(nodes) > MAX_NODES:
            return {"ok": False, "error": f"too many nodes (> {MAX_NODES})"}
        if not isinstance(lines, list) or len(lines) > MAX_LINES:
            return {"ok": False, "error": f"lines must be a list (<= {MAX_LINES})"}
        if not isinstance(loads, list) or len(loads) > MAX_LOADS:
            return {"ok": False, "error": f"loads must be a list (<= {MAX_LOADS})"}
        if not isinstance(source, dict):
            return {"ok": False, "error": "source must be a mapping"}
        node_ids = [_int(n.get("id"), "node id") for n in nodes if isinstance(n, dict)]
        if len(node_ids) != len(nodes) or len(set(node_ids)) != len(node_ids):
            return {"ok": False, "error": "node ids must be unique integers"}
        for line in lines:
            if not isinstance(line, dict):
                return {"ok": False, "error": "each line must be a mapping"}
            if _int(line.get("from_node"), "from_node") not in node_ids:
                return {"ok": False, "error": "line from_node must reference a node"}
            if _int(line.get("to_node"), "to_node") not in node_ids:
                return {"ok": False, "error": "line to_node must reference a node"}
        for load in loads:
            if not isinstance(load, dict):
                return {"ok": False, "error": "each load must be a mapping"}
            if _int(load.get("node"), "load node") not in node_ids:
                return {"ok": False, "error": "load node must reference a node"}
        if _int(source.get("node"), "source node") not in node_ids:
            return {"ok": False, "error": "source node must reference a node"}

        node_arr = initialize_array("input", "node", len(nodes))
        node_arr["id"] = node_ids
        node_arr["u_rated"] = [_num(n.get("u_rated"), "u_rated", 100, 1_000_000) for n in nodes]

        line_arr = initialize_array("input", "line", max(1, len(lines)))
        if lines:
            line_arr["id"] = [_int(l.get("id", i + 10), "line id") for i, l in enumerate(lines)]
            line_arr["from_node"] = [_int(l.get("from_node"), "from_node") for l in lines]
            line_arr["to_node"] = [_int(l.get("to_node"), "to_node") for l in lines]
            line_arr["from_status"] = 1
            line_arr["to_status"] = 1
            line_arr["r1"] = [_num(l.get("r1", 0.25), "r1", 0, 1000) for l in lines]
            line_arr["x1"] = [_num(l.get("x1", 0.2), "x1", 0, 1000) for l in lines]
            line_arr["c1"] = [_num(l.get("c1", 1e-5), "c1", 0, 1) for l in lines]
            line_arr["tan1"] = [_num(l.get("tan1", 0.0), "tan1", 0, 100) for l in lines]
        else:
            line_arr = line_arr[:0]

        source_arr = initialize_array("input", "source", 1)
        source_arr["id"] = [999_001]
        source_arr["node"] = [_int(source.get("node"), "source node")]
        source_arr["status"] = 1
        source_arr["u_ref"] = _num(source.get("u_ref", 1.0), "u_ref", 0.5, 1.5)

        load_arr = initialize_array("input", "sym_load", max(1, len(loads)))
        if loads:
            load_arr["id"] = [_int(l.get("id", 500 + i), "load id") for i, l in enumerate(loads)]
            load_arr["node"] = [_int(l.get("node"), "load node") for l in loads]
            load_arr["status"] = 1
            load_arr["type"] = LoadGenType.const_power
            load_arr["p_specified"] = [_num(l.get("p", 0), "p", -1e9, 1e9) for l in loads]
            load_arr["q_specified"] = [_num(l.get("q", 0), "q", -1e9, 1e9) for l in loads]
        else:
            load_arr = load_arr[:0]

        model = PowerGridModel({"node": node_arr, "line": line_arr,
                                "source": source_arr, "sym_load": load_arr})
        result = model.calculate_power_flow()
        node_u = [round(float(u), 3) for u in result["node"]["u"]]
        node_angle = [round(float(a), 6) for a in result["node"]["u_angle"]]
        line_p = [round(float(p), 1) for p in result["line"]["p_from"]] if len(lines) else []
        line_q = [round(float(q), 1) for q in result["line"]["q_from"]] if len(lines) else []
        rated = [float(n.get("u_rated")) for n in nodes]
        per_unit = [round(u / r, 6) for u, r in zip(node_u, rated)]
        return {"ok": True, "nodes": len(node_ids), "lines": len(lines),
                "loads": len(loads), "node_voltage_v": node_u,
                "node_angle_rad": node_angle, "voltage_pu": per_unit,
                "min_voltage_pu": min(per_unit) if per_unit else None,
                "max_voltage_pu": max(per_unit) if per_unit else None,
                "line_p_from_w": line_p, "line_q_from_var": line_q,
                "solver": f"power-grid-model {INSTALLED_VERSION}"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def info() -> Dict[str, Any]:
    return {
        "number": 293,
        "name": "Power Grid Model",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["load_flow", "info"],
        "native_tools": ["pgm_load_flow", "pgm_info"],
        "limits": {"max_nodes": MAX_NODES, "max_lines": MAX_LINES, "max_loads": MAX_LOADS},
        "note": "real AC load flow via the installed MPL-2.0 package",
    }


def tool_load_flow(nodes: Any, lines: Any, source: Any, loads: Any) -> Dict[str, Any]:
    return load_flow(nodes, lines, source, loads)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "load_flow", "info", "tool_load_flow", "tool_info"]
