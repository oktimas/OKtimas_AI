"""Native ops for the sixteen domains added by Hassan's Batch 13 list (760).

Pure standard library, deterministic, no network, no upstream code copied.
Each function is written from the public specification of the domain it serves:

* `robotics-middleware`   — ROS 2 graph / QoS / TF / launch semantics
* `autonomy-stack`       — AV scenario, sensor budget, UAV flight energy, geofence
* `quality-management`   — SPC control charts, capability, FMEA, CAPA/8D
* `predictive-maintenance` — bearing fault frequencies, vibration features, RUL
* `telecom-oss`          — usage rating, SLA, Erlang capacity, CDR hygiene
* `aml-kyc`              — sanctions name matching, risk scoring, transaction rules
* `dfir-forensics`       — super-timeline, artefact triage, hash manifests
* `defi-protocol`        — constant-product quotes, impermanent loss, LP metrics
* `zk-proofs`            — constraint budget, proof size, trusted-setup planning
* `clinical-informatics` — HL7 v2 parsing, FHIR checks, DICOM sizing, terminology
* `data-platform`        — partition/files sizing, compaction, table design, scan cost
* `geo-spatial`          — slippy tiles, GeoJSON validity, reprojection planning
* `precision-ag`         — coverage, spray job planning, ISOBUS message plan
* `bim-plm`              — model QA, quantity take-off, handover deliverable checks
* `weather-climate`      — GRIB inventory, station QC, forecast verification
* `scholarly-publishing` — DOI normalisation, citation parsing, metadata completeness
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

_WORD = re.compile(r"[a-z0-9]+")


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def _nums(values: Any) -> List[float]:
    out: List[float] = []
    for raw in _as_list(values):
        try:
            out.append(float(raw))
        except (TypeError, ValueError):
            continue
    return out


def _f(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _stdev(xs: Sequence[float]) -> float:
    """Sample standard deviation (n-1); 0 for fewer than two points."""
    n = len(xs)
    if n < 2:
        return 0.0
    mu = _mean(xs)
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1))


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _round(value: float, digits: int = 3) -> float:
    return round(float(value), digits)


# --------------------------------------------------------------------------- #
# robotics-middleware
# --------------------------------------------------------------------------- #
def ros_graph_plan(nodes: Optional[Iterable[Any]] = None,
                   topics: Optional[Dict[str, Any]] = None,
                   rate_hz: float = 10.0) -> Dict[str, Any]:
    """Size a ROS 2 graph: per-node bandwidth, bus load and queue advice.

    `nodes` is `[{name, pub: [topic], sub: [topic]}]`; `topics` maps a topic to
    `{hz, bytes}`.  Deterministic: same graph, same numbers.
    """
    graph = [n for n in _as_list(nodes) if isinstance(n, dict)]
    spec = {str(k): v for k, v in (topics or {}).items() if isinstance(v, dict)}
    if not graph:
        return {"nodes": 0, "topics": 0, "note": "pass nodes=[{name,pub:[],sub:[]}], topics={t:{hz,bytes}}"}
    per_topic: Dict[str, float] = {}
    for name, meta in spec.items():
        hz = _f(meta.get("hz"), 0.0)
        size = _f(meta.get("bytes"), 0.0)
        per_topic[name] = hz * size
    per_node: List[Dict[str, Any]] = []
    bus_total = 0.0
    warnings: List[str] = []
    for node in graph:
        label = str(node.get("name") or "node")
        pubs = [str(t) for t in _as_list(node.get("pub"))]
        subs = [str(t) for t in _as_list(node.get("sub"))]
        tx = sum(per_topic.get(t, 0.0) for t in pubs)
        rx = sum(per_topic.get(t, 0.0) for t in subs)
        unknown = [t for t in pubs + subs if t not in spec]
        if unknown:
            warnings.append("%s references topics with no size: %s" % (label, ", ".join(unknown[:3])))
        if tx + rx > 5_000_000:
            warnings.append("%s moves %.1f MB/s — consider intra-process comms or a custom QoS"
                            % (label, (tx + rx) / 1e6))
        bus_total += tx
        per_node.append({"node": label, "tx_kbps": _round(tx / 1000, 1),
                         "rx_kbps": _round(rx / 1000, 1), "topics": len(pubs) + len(subs)})
    period_ms = 1000.0 / rate_hz if rate_hz else 0.0
    per_node.sort(key=lambda r: -(r["tx_kbps"] + r["rx_kbps"]))
    return {
        "nodes": len(per_node), "topics": len(spec),
        "bus_kbps": _round(bus_total / 1000, 1),
        "loop_period_ms": _round(period_ms, 2),
        "budget_per_node_ms": _round(period_ms * 0.1, 3) if period_ms else 0.0,
        "busiest": per_node[0] if per_node else {},
        "per_node": per_node[:20], "warnings": warnings,
    }


def qos_profile(reliability: str = "reliable", depth: int = 10,
                durability: str = "volatile", deadline_ms: float = 0.0,
                lifespan_ms: float = 0.0) -> Dict[str, Any]:
    """Translate a ROS 2 QoS intent into a concrete profile plus compatibility notes."""
    rel = str(reliability or "reliable").lower()
    dur = str(durability or "volatile").lower()
    warnings: List[str] = []
    if rel not in ("reliable", "best_effort"):
        warnings.append("reliability must be reliable or best_effort — defaulting to reliable")
        rel = "reliable"
    if dur not in ("volatile", "transient_local", "transient", "persistent"):
        warnings.append("durability must be volatile or transient_local — defaulting to volatile")
        dur = "volatile"
    depth = max(1, int(_f(depth, 10)))
    if depth > 100:
        warnings.append("depth %d is large for a realtime loop — 1-10 is typical" % depth)
    if rel == "best_effort" and dur == "transient_local":
        warnings.append("transient_local only works with reliable readers — publishers may be incompatible")
    if deadline_ms:
        if deadline_ms < 1.0:
            warnings.append("deadline under 1 ms is below typical DDS resolution")
    profile = {
        "reliability": rel, "depth": depth,
        "durability": "transient_local" if dur in ("transient", "persistent") else dur,
        "history": "keep_last",
        "deadline_ms": _round(deadline_ms, 3) if deadline_ms else None,
        "lifespan_ms": _round(lifespan_ms, 3) if lifespan_ms else None,
        "queue_bytes_hint": depth * 64,
    }
    if deadline_ms and lifespan_ms and lifespan_ms < deadline_ms:
        warnings.append("lifespan shorter than deadline — samples expire before they are due")
    return {"profile": profile, "warnings": warnings,
            "compatible_with": ["reliable" if rel == "reliable" else "best_effort", "volatile" if profile["durability"] == "volatile" else "transient_local"]}


def tf_tree_check(frames: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Validate a TF frame tree: single parent per child, no cycles, depth."""
    edges = [f for f in _as_list(frames) if isinstance(f, dict)]
    if not edges:
        return {"frames": 0, "note": "pass frames=[{parent, child}]"}
    parent_of: Dict[str, str] = {}
    parents: set = set()
    children: set = set()
    problems: List[str] = []
    for edge in edges:
        parent = str(edge.get("parent") or "").strip()
        child = str(edge.get("child") or "").strip()
        if not parent or not child:
            problems.append("edge with empty parent/child: %r" % (edge,))
            continue
        if parent == child:
            problems.append("%s is its own parent" % child)
            continue
        if child in parent_of and parent_of[child] != parent:
            problems.append("%s has two parents (%s and %s)" % (child, parent_of[child], parent))
        parent_of[child] = parent
        parents.add(parent)
        children.add(child)
    roots = sorted(parents - children)
    if len(roots) > 1:
        problems.append("multiple roots: %s" % ", ".join(roots))
    depths: Dict[str, int] = {}

    def depth(frame: str, seen: Tuple[str, ...] = ()) -> int:
        if frame in depths:
            return depths[frame]
        if frame in seen:
            raise ValueError("cycle at %s" % frame)
        parent = parent_of.get(frame)
        value = 0 if parent is None else depth(parent, seen + (frame,)) + 1
        depths[frame] = value
        return value

    deepest = ""
    try:
        for frame in sorted(parent_of):
            if depth(frame) > depths.get(deepest, -1):
                deepest = frame
    except ValueError as exc:
        problems.append(str(exc))
    return {
        "frames": len(children), "roots": roots, "problems": problems,
        "max_depth": depths.get(deepest, 0), "deepest_frame": deepest,
        "ok": not problems,
    }


def launch_plan(nodes: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Order a launch by declared dependencies, in deterministic waves."""
    rows = [n for n in _as_list(nodes) if isinstance(n, dict)]
    if not rows:
        return {"nodes": 0, "note": "pass nodes=[{name, after:[name]}]"}
    names = [str(r.get("name") or "node") for r in rows]
    deps = {str(r.get("name") or "node"): [str(d) for d in _as_list(r.get("after"))] for r in rows}
    waves: List[List[str]] = []
    done: set = set()
    remaining = list(names)
    while remaining:
        wave = sorted(n for n in remaining if all(d in done or d not in deps for d in deps.get(n, [])))
        if not wave:
            return {"nodes": len(rows), "waves": waves, "cycle": sorted(remaining),
                    "ok": False, "note": "dependency cycle — these never become launchable"}
        waves.append(wave)
        done.update(wave)
        remaining = [n for n in remaining if n not in done]
    return {"nodes": len(rows), "waves": waves, "wave_count": len(waves), "ok": True}


# --------------------------------------------------------------------------- #
# autonomy-stack
# --------------------------------------------------------------------------- #
def drive_scenario(agents: Optional[Iterable[Any]] = None, duration_s: float = 20.0,
                   dt_s: float = 0.1) -> Dict[str, Any]:
    """Run a deterministic car-following (IDM) micro-scenario and report safety margins."""
    rows = [a for a in _as_list(agents) if isinstance(a, dict)]
    if not rows:
        return {"agents": 0, "note": "pass agents=[{id, speed_mps, gap_m, desired_speed_mps}]"}
    duration = max(0.1, _f(duration_s, 20.0))
    dt = max(0.01, _f(dt_s, 0.1))
    steps = int(duration / dt)
    state = []
    for index, agent in enumerate(rows):
        state.append({
            "id": str(agent.get("id") or "a%d" % index),
            "v": max(0.0, _f(agent.get("speed_mps"), 10.0)),
            "gap": max(0.5, _f(agent.get("gap_m"), 20.0)),
            "v0": max(0.0, _f(agent.get("desired_speed_mps"), 20.0)),
            "pos": 0.0,
        })
    # Followers start behind their leader by the declared gap (center distance
    # = gap + 5 m car length).  Without this every car begins at pos 0.0, the
    # follower's first measured gap clamps to 0.1 m and every run reports a
    # phantom collision (all 20 autonomy-stack repos failed, 2026-12-08).
    for i in range(1, len(state)):
        state[i]["pos"] = state[i - 1]["pos"] - (state[i]["gap"] + 5.0)
    a_max, b_comf, s0, t_head, delta = 1.5, 2.0, 2.0, 1.2, 4.0
    min_gap = {s["id"]: s["gap"] for s in state}
    min_ttc = {s["id"]: float("inf") for s in state}
    for _ in range(steps):
        for i, car in enumerate(state):
            lead = state[i - 1] if i > 0 else None
            if lead is None:
                acc = a_max * (1 - (car["v"] / car["v0"]) ** delta) if car["v0"] > 0 else -car["v"]
            else:
                dv = car["v"] - lead["v"]
                s_star = s0 + max(0.0, car["v"] * t_head + car["v"] * dv / (2 * math.sqrt(a_max * b_comf)))
                gap = max(0.1, lead["pos"] - car["pos"] - 5.0)
                acc = a_max * (1 - (car["v"] / car["v0"]) ** delta - (s_star / gap) ** 2) if car["v0"] > 0 else -car["v"]
            car["v"] = max(0.0, car["v"] + acc * dt)
            car["pos"] += car["v"] * dt
            if lead is not None:
                gap = max(0.1, lead["pos"] - car["pos"] - 5.0)
                min_gap[car["id"]] = min(min_gap[car["id"]], gap)
                if car["v"] > lead["v"]:
                    min_ttc[car["id"]] = min(min_ttc[car["id"]], gap / (car["v"] - lead["v"]))
    collisions = [cid for cid, gap in min_gap.items() if gap <= 0.5]
    hard = [cid for cid, ttc in min_ttc.items() if ttc < 1.5]
    return {
        "agents": len(state), "steps": steps, "dt_s": dt, "duration_s": duration,
        "final_speeds_mps": {s["id"]: _round(s["v"], 2) for s in state},
        "travel_m": {s["id"]: _round(s["pos"], 1) for s in state},
        "min_gap_m": {k: _round(v, 2) for k, v in min_gap.items()},
        "min_ttc_s": {k: (None if v == float("inf") else _round(v, 2)) for k, v in min_ttc.items()},
        "collisions": collisions, "hard_brake_risk": hard,
        "ok": not collisions,
    }


def sensor_fusion_plan(sensors: Optional[Iterable[Any]] = None,
                       target_latency_ms: float = 50.0) -> Dict[str, Any]:
    """Check an AV sensor suite: rate mix, timestamp alignment and blind spots."""
    rows = [s for s in _as_list(sensors) if isinstance(s, dict)]
    if not rows:
        return {"sensors": 0, "note": "pass sensors=[{type, hz, range_m, fov_deg}]"}
    rates = [_f(s.get("hz"), 10.0) for s in rows]
    lcm = 1
    for rate in rates:
        r = max(1, int(round(rate)))
        lcm = lcm * r // math.gcd(lcm, r) if lcm else r
    slowest = min(rates) if rates else 0.0
    align_ms = 1000.0 / slowest if slowest else 0.0
    coverage = sum(min(360.0, _f(s.get("fov_deg"), 90.0)) for s in rows)
    long_range = max((_f(s.get("range_m"), 0.0) for s in rows), default=0.0)
    warnings: List[str] = []
    if align_ms > target_latency_ms:
        warnings.append("slowest sensor period %.1f ms exceeds the %.1f ms fusion target" % (align_ms, target_latency_ms))
    if coverage < 180:
        warnings.append("total FOV %.0f° leaves blind sectors — add a sensor or widen FOV" % coverage)
    if long_range < 80:
        warnings.append("longest range %.0f m is short for highway speed" % long_range)
    return {
        "sensors": len(rows), "rates_hz": sorted(rates),
        "common_rate_hz": lcm, "alignment_window_ms": _round(align_ms, 2),
        "coverage_deg": _round(min(360.0, coverage), 1), "longest_range_m": long_range,
        "warnings": warnings, "ok": not warnings,
    }


def flight_plan(waypoints: Optional[Iterable[Any]] = None, speed_mps: float = 12.0,
                battery_wh: float = 90.0, power_w: float = 220.0,
                reserve_pct: float = 20.0) -> Dict[str, Any]:
    """Plan a multirotor mission: distance, endurance, energy margin and RTL check."""
    points: List[Tuple[float, float, float]] = []
    for raw in _as_list(waypoints):
        if isinstance(raw, dict):
            points.append((_f(raw.get("x"), 0.0), _f(raw.get("y"), 0.0), _f(raw.get("z"), 30.0)))
        elif isinstance(raw, (list, tuple)) and len(raw) >= 2:
            points.append((_f(raw[0]), _f(raw[1]), _f(raw[2]) if len(raw) > 2 else 30.0))
    if len(points) < 2:
        return {"waypoints": len(points), "note": "pass waypoints=[{x,y,z}] with at least two points"}
    dist = 0.0
    climb = 0.0
    for a, b in zip(points, points[1:]):
        dist += math.dist(a, b)
        climb += max(0.0, b[2] - a[2])
    speed = max(0.5, _f(speed_mps, 12.0))
    flight_s = dist / speed
    hover_s = climb / 2.5
    energy = (flight_s + hover_s) * max(1.0, _f(power_w, 220.0)) / 3600.0
    usable = max(0.0, _f(battery_wh, 90.0) * (1 - _f(reserve_pct, 20.0) / 100.0))
    rtl = math.dist(points[-1], points[0]) / speed
    rtl_energy = rtl * max(1.0, _f(power_w, 220.0)) / 3600.0
    feasible = energy + rtl_energy <= usable
    return {
        "waypoints": len(points), "distance_m": _round(dist, 1), "climb_m": _round(climb, 1),
        "flight_time_s": _round(flight_s, 1), "energy_wh": _round(energy, 2),
        "usable_wh": _round(usable, 2), "rtl_time_s": _round(rtl, 1),
        "rtl_energy_wh": _round(rtl_energy, 2),
        "margin_wh": _round(usable - energy - rtl_energy, 2), "feasible": feasible,
    }


def geofence_check(points: Optional[Iterable[Any]] = None,
                   polygon: Optional[Iterable[Any]] = None,
                   max_alt_m: float = 120.0) -> Dict[str, Any]:
    """Ray-cast each point against a polygon and check the altitude ceiling."""
    ring: List[Tuple[float, float]] = []
    for raw in _as_list(polygon):
        if isinstance(raw, dict):
            ring.append((_f(raw.get("x")), _f(raw.get("y"))))
        elif isinstance(raw, (list, tuple)) and len(raw) >= 2:
            ring.append((_f(raw[0]), _f(raw[1])))
    if len(ring) < 3:
        return {"points": 0, "note": "pass polygon=[{x,y}, ...] with at least three vertices"}
    pts = []
    for raw in _as_list(points):
        if isinstance(raw, dict):
            pts.append((_f(raw.get("x")), _f(raw.get("y")), _f(raw.get("z"), 0.0)))
        elif isinstance(raw, (list, tuple)) and len(raw) >= 2:
            pts.append((_f(raw[0]), _f(raw[1]), _f(raw[2]) if len(raw) > 2 else 0.0))

    def inside(x: float, y: float) -> bool:
        hit = False
        j = len(ring) - 1
        for i in range(len(ring)):
            xi, yi = ring[i]
            xj, yj = ring[j]
            if (yi > y) != (yj > y):
                x_cross = (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi
                if x < x_cross:
                    hit = not hit
            j = i
        return hit

    outside = []
    too_high = []
    for index, (x, y, z) in enumerate(pts):
        if not inside(x, y):
            outside.append(index)
        if z > max_alt_m:
            too_high.append(index)
    return {
        "points": len(pts), "vertices": len(ring),
        "outside": outside, "above_ceiling": too_high,
        "ceiling_m": max_alt_m,
        "ok": not outside and not too_high,
    }


# --------------------------------------------------------------------------- #
# quality-management
# --------------------------------------------------------------------------- #
def spc_chart(values: Optional[Iterable[Any]] = None, subgroup: int = 1,
              chart: str = "xbar_r") -> Dict[str, Any]:
    """Compute an X-bar/R (or I-MR) control chart with the classic Western Electric signals."""
    data = _nums(values)
    size = max(1, int(_f(subgroup, 1)))
    if len(data) < max(2, size):
        return {"points": len(data), "note": "need at least two subgroups of data"}
    charts = str(chart or "xbar_r").lower()
    if size == 1:
        charts = "i_mr"
    # constants for n = 2..10 (ASTM / Montgomery tables)
    A2 = {2: 1.880, 3: 1.023, 4: 0.729, 5: 0.577, 6: 0.483, 7: 0.419, 8: 0.373, 9: 0.337, 10: 0.308}
    D4 = {2: 3.267, 3: 2.574, 4: 2.282, 5: 2.114, 6: 2.004, 7: 1.924, 8: 1.864, 9: 1.816, 10: 1.777}
    D3 = {2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.076, 8: 0.136, 9: 0.184, 10: 0.223}
    groups: List[List[float]] = [data[i:i + size] for i in range(0, len(data) - size + 1, size)]
    means = [_mean(g) for g in groups]
    ranges = [max(g) - min(g) for g in groups]
    center = _mean(means)
    if charts == "i_mr":
        mr_bar = _mean([abs(b - a) for a, b in zip(data, data[1:])]) or 0.0
        ucl, lcl = center + 2.66 * mr_bar, center - 2.66 * mr_bar
        sigma = mr_bar / 1.128
        r_bar = 0.0
        r_ucl = 0.0
        r_lcl = 0.0
    else:
        n = max(2, min(10, size))
        r_bar = _mean(ranges)
        ucl, lcl = center + A2[n] * r_bar, center - A2[n] * r_bar
        sigma = (r_bar / (1.128 if n == 2 else 2.059 if n == 3 else 2.326 if n == 4 else 2.534)) or 0.0
        if n in D4:
            r_ucl = D4[n] * r_bar
            r_lcl = D3[n] * r_bar
        else:
            r_ucl, r_lcl = r_bar * 3.267, 0.0
    out_high = [i for i, m in enumerate(means) if m > ucl]
    out_low = [i for i, m in enumerate(means) if m < lcl]
    signals: List[str] = []
    if out_high or out_low:
        signals.append("point beyond 3 sigma: %s" % (out_high + out_low))
    run = 1
    longest = 1
    for a, b in zip(means, means[1:]):
        run = run + 1 if (b > center) == (a > center) else 1
        longest = max(longest, run)
    if longest >= 8:
        signals.append("%d points on one side of the centre line (rule: 8)" % longest)
    return {
        "subgroup": size, "chart": charts, "subgroups": len(groups),
        "center": _round(center, 4), "ucl": _round(ucl, 4), "lcl": _round(lcl, 4),
        "sigma_est": _round(sigma, 5),
        "r_bar": _round(_mean(ranges), 4),
        "r_ucl": _round(r_ucl, 4), "r_lcl": _round(r_lcl, 4),
        "beyond_limits": sorted(out_high + out_low), "longest_run": longest,
        "signals": signals, "in_control": not signals,
    }


def process_capability(values: Optional[Iterable[Any]] = None, lsl: float = 0.0,
                       usl: float = 1.0) -> Dict[str, Any]:
    """Cp/Cpk, PPM defect estimate and a plain-language verdict for a measured process."""
    data = _nums(values)
    if len(data) < 2:
        return {"n": len(data), "note": "need at least two measurements"}
    low, high = _f(lsl, 0.0), _f(usl, 1.0)
    if high <= low:
        return {"n": len(data), "error": "usl must be greater than lsl"}
    mu, sigma = _mean(data), _stdev(data)
    if sigma == 0:
        return {"n": len(data), "mean": _round(mu, 4), "sigma": 0.0,
                "cp": None, "cpk": None, "note": "zero variance — capability is undefined"}
    cp = (high - low) / (6 * sigma)
    cpu = (high - mu) / (3 * sigma)
    cpl = (mu - low) / (3 * sigma)
    cpk = min(cpu, cpl)
    ppm = (_norm_cdf((low - mu) / sigma) + (1 - _norm_cdf((high - mu) / sigma))) * 1e6
    verdict = ("excellent" if cpk >= 1.67 else "capable" if cpk >= 1.33 else
               "marginal" if cpk >= 1.0 else "not capable")
    return {
        "n": len(data), "mean": _round(mu, 4), "sigma": _round(sigma, 5),
        "cp": _round(cp, 3), "cpk": _round(cpk, 3),
        "cpu": _round(cpu, 3), "cpl": _round(cpl, 3),
        "ppm_estimated": _round(ppm, 1), "sigma_level": _round(cpk * 3, 2),
        "verdict": verdict, "centered": _round(abs(cpu - cpl), 3) < 0.1,
    }


def fmea_rpn(items: Optional[Iterable[Any]] = None, threshold: int = 100) -> Dict[str, Any]:
    """Rank failure modes by RPN (S x O x D) and flag the ones needing action."""
    rows = [i for i in _as_list(items) if isinstance(i, dict)]
    if not rows:
        return {"items": 0, "note": "pass items=[{failure, severity, occurrence, detection}]"}
    scored: List[Dict[str, Any]] = []
    for index, item in enumerate(rows):
        s = max(1, min(10, int(_f(item.get("severity"), 5))))
        o = max(1, min(10, int(_f(item.get("occurrence"), 5))))
        d = max(1, min(10, int(_f(item.get("detection"), 5))))
        scored.append({
            "failure": str(item.get("failure") or "item %d" % (index + 1)),
            "severity": s, "occurrence": o, "detection": d, "rpn": s * o * d,
        })
    scored.sort(key=lambda r: (-r["rpn"], r["failure"]))
    limit = max(1, int(_f(threshold, 100)))
    action = [r["failure"] for r in scored if r["rpn"] >= limit]
    for rank, row in enumerate(scored, start=1):
        row["rank"] = rank
        row["action"] = "mitigate" if row["rpn"] >= limit else "monitor"
        row["critical"] = row["severity"] >= 9 and row["occurrence"] >= 4
    return {
        "items": len(scored), "threshold": limit, "max_rpn": scored[0]["rpn"],
        "mean_rpn": _round(_mean([r["rpn"] for r in scored]), 1),
        "action_required": action, "critical_count": sum(1 for r in scored if r["critical"]),
        "ranked": scored[:20],
    }


def capa_plan(finding: str = "", severity: str = "major",
              containment_hours: float = 24.0) -> Dict[str, Any]:
    """Build an 8D-shaped CAPA plan for one finding, with owners and due offsets."""
    text = str(finding or "").strip()
    if not text:
        return {"ok": False, "error": "finding is required"}
    level = str(severity or "major").lower()
    factor = {"critical": 0.5, "major": 1.0, "minor": 2.0}.get(level, 1.0)
    containment = max(1.0, _f(containment_hours, 24.0))
    steps = [
        ("D1 team", "assign owner, QA and process engineer", 0.5),
        ("D2 describe", "state the problem with data, lot and date", 1.0),
        ("D3 contain", "quarantine stock, notify customers if shipped", containment),
        ("D4 root cause", "5-why + fishbone, verify with a test", containment * 3),
        ("D5 correct", "choose the permanent fix and prove it on a pilot", containment * 5),
        ("D6 validate", "run the fix, check capability/defect rate", containment * 7),
        ("D7 prevent", "update FMEA, control plan, work instruction", containment * 8),
        ("D8 close", "recognise the team, archive evidence", containment * 10),
    ]
    plan = [{"stage": stage, "action": action, "due_hours": _round(hours * factor, 1)}
            for stage, action, hours in steps]
    return {
        "finding": text, "severity": level, "ok": True,
        "containment_hours": containment, "plan": plan,
        "total_hours": _round(plan[-1]["due_hours"], 1),
        "escalate": level == "critical",
    }


# --------------------------------------------------------------------------- #
# predictive-maintenance
# --------------------------------------------------------------------------- #
def bearing_fault_freqs(pitch_dia_mm: float = 39.0, ball_dia_mm: float = 7.94,
                        n_balls: int = 9, contact_angle_deg: float = 0.0,
                        rpm: float = 1500.0) -> Dict[str, Any]:
    """Classic rolling-element fault frequencies (BPFO, BPFI, BSF, FTF) for one bearing."""
    d = _f(ball_dia_mm, 7.94)
    D = _f(pitch_dia_mm, 39.0)
    n = max(1, int(_f(n_balls, 9)))
    if D <= 0 or d <= 0 or d >= D:
        return {"error": "ball diameter must be positive and smaller than pitch diameter"}
    theta = math.radians(_f(contact_angle_deg, 0.0))
    fr = max(0.0, _f(rpm, 1500.0)) / 60.0
    ratio = (d / D) * math.cos(theta)
    bpfo = (n / 2.0) * fr * (1 - ratio)
    bpfi = (n / 2.0) * fr * (1 + ratio)
    bsf = (D / (2.0 * d)) * fr * (1 - ratio ** 2)
    ftf = (fr / 2.0) * (1 - ratio)
    return {
        "shaft_hz": _round(fr, 4), "bpfo_hz": _round(bpfo, 3), "bpfi_hz": _round(bpfi, 3),
        "bsf_hz": _round(bsf, 3), "ftf_hz": _round(ftf, 3),
        "orders": {"bpfo": _round(bpfo / fr, 3) if fr else 0.0,
                   "bpfi": _round(bpfi / fr, 3) if fr else 0.0,
                   "bsf": _round(bsf / fr, 3) if fr else 0.0},
        "harmonics": {"bpfo": [_round(bpfo * k, 2) for k in (1, 2, 3)],
                      "bpfi": [_round(bpfi * k, 2) for k in (1, 2, 3)]},
        "note": "compare against the measured envelope spectrum; a peak within 1-2% of a line is a candidate fault",
    }


def vibration_features(samples: Optional[Iterable[Any]] = None,
                       fs_hz: float = 20000.0) -> Dict[str, Any]:
    """Time-domain condition indicators used by most vibration-based PdM pipelines."""
    data = _nums(samples)
    if len(data) < 4:
        return {"n": len(data), "note": "need at least four samples"}
    mu = _mean(data)
    centred = [x - mu for x in data]
    rms = math.sqrt(sum(x * x for x in centred) / len(centred))
    peak = max(abs(x) for x in centred)
    var = sum(x * x for x in centred) / len(centred)
    m4 = sum(x ** 4 for x in centred) / len(centred)
    kurtosis = (m4 / (var ** 2)) if var > 0 else 0.0
    zero_cross = sum(1 for a, b in zip(centred, centred[1:]) if (a < 0) != (b < 0))
    crest = peak / rms if rms else 0.0
    fs = max(1.0, _f(fs_hz, 20000.0))
    return {
        "n": len(data), "mean": _round(mu, 5), "rms": _round(rms, 5),
        "peak": _round(peak, 5), "crest_factor": _round(crest, 3),
        "kurtosis": _round(kurtosis, 3),
        "zero_cross_hz": _round(zero_cross * fs / (2 * len(data)), 2),
        "bandwidth_hz": _round(fs / 2, 1),
        "indicators": {
            "impacting": kurtosis > 4.0,
            "wear": crest < 3.0 and kurtosis < 3.5,
            "healthy": 2.5 <= kurtosis <= 4.0,
        },
    }


def rul_estimate(history: Optional[Iterable[Any]] = None,
                 threshold: float = 0.8) -> Dict[str, Any]:
    """Remaining-useful-life from a health-index history, with a convexity warning."""
    points: List[Tuple[float, float]] = []
    for raw in _as_list(history):
        if isinstance(raw, dict):
            points.append((_f(raw.get("t")), _f(raw.get("health"))))
        elif isinstance(raw, (list, tuple)) and len(raw) >= 2:
            points.append((_f(raw[0]), _f(raw[1])))
    if len(points) < 3:
        return {"points": len(points), "note": "pass history=[{t, health}] with at least three points"}
    points.sort()
    limit = _f(threshold, 0.8)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    mx, my = _mean(xs), _mean(ys)
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0:
        return {"points": n, "error": "all timestamps identical"}
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom
    intercept = my - slope * mx
    residuals = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    rmse = math.sqrt(sum(r * r for r in residuals) / n)
    if slope >= 0:
        return {"points": n, "slope": _round(slope, 6), "rmse": _round(rmse, 5),
                "rul": None, "note": "health is not degrading — no extrapolation"}
    crossing = (limit - intercept) / slope
    remaining = max(0.0, crossing - xs[-1])
    recent = ys[-3:]
    curvature = (recent[2] - 2 * recent[1] + recent[0]) if len(recent) == 3 else 0.0
    warnings = []
    if curvature < -0.01:
        warnings.append("degradation is accelerating — linear RUL is optimistic")
    return {
        "points": n, "slope": _round(slope, 6), "rmse": _round(rmse, 5),
        "threshold": limit, "crossing_t": _round(crossing, 2),
        "rul": _round(remaining, 2), "unit": "same as t",
        "confidence_band": [_round(max(0.0, remaining - 2 * rmse / abs(slope)), 2) if slope else 0.0,
                            _round(remaining + 2 * rmse / abs(slope), 2)],
        "warnings": warnings,
    }


# --------------------------------------------------------------------------- #
# telecom-oss
# --------------------------------------------------------------------------- #
def usage_rating(events: Optional[Iterable[Any]] = None, tiers: Optional[Iterable[Any]] = None,
                 currency: str = "USD") -> Dict[str, Any]:
    """Rate usage events against flat or graduated (tiered) tariffs."""
    rows = [e for e in _as_list(events) if isinstance(e, dict)]
    if not rows:
        return {"events": 0, "note": "pass events=[{qty, unit, rate}]"}
    limits = [( _f(t.get("up_to"), float("inf")), _f(t.get("rate"), 0.0))
              for t in _as_list(tiers) if isinstance(t, dict)]
    limits.sort(key=lambda p: p[0])
    total = 0.0
    lines: List[Dict[str, Any]] = []
    for index, event in enumerate(rows):
        qty = _f(event.get("qty"), 0.0)
        unit = str(event.get("unit") or "unit")
        if limits and _f(event.get("rate"), 0.0) == 0.0:
            remaining = max(0.0, qty)
            charge = 0.0
            for up_to, rate in limits:
                band = min(remaining, up_to) if up_to != float("inf") else remaining
                if band <= 0:
                    continue
                charge += band * rate
                remaining -= band
                if remaining <= 0:
                    break
        else:
            charge = qty * _f(event.get("rate"), 0.0)
        total += charge
        lines.append({"event": index, "qty": _round(qty, 3), "unit": unit,
                      "charge": _round(charge, 4)})
    return {
        "events": len(rows), "currency": currency, "total": _round(total, 4),
        "tiered": bool(limits), "tiers": len(limits), "lines": lines[:40],
    }


def sla_breach(incidents: Optional[Iterable[Any]] = None, target_minutes: float = 240.0,
               period_hours: float = 720.0) -> Dict[str, Any]:
    """Availability, MTTR, breach count and the credit tier a period would earn."""
    rows = [i for i in _as_list(incidents) if isinstance(i, dict)]
    period = max(1.0, _f(period_hours, 720.0)) * 60.0
    target = max(1.0, _f(target_minutes, 240.0))
    down = sum(max(0.0, _f(i.get("minutes"), 0.0)) for i in rows)
    resolved = [max(0.0, _f(i.get("minutes"), 0.0)) for i in rows if i.get("resolved", True)]
    breaches = [str(i.get("id") or idx) for idx, i in enumerate(rows)
                if max(0.0, _f(i.get("minutes"), 0.0)) > target]
    uptime = max(0.0, (period - down) / period)
    availability = 100.0 * uptime
    mttr = _mean(resolved) if resolved else 0.0
    if availability >= 99.95:
        credit = 0
    elif availability >= 99.9:
        credit = 10
    elif availability >= 99.0:
        credit = 25
    elif availability >= 95.0:
        credit = 50
    else:
        credit = 100
    return {
        "incidents": len(rows), "downtime_minutes": _round(down, 1),
        "period_minutes": _round(period, 1), "availability_pct": _round(availability, 4),
        "unavailable_minutes": _round(period - down, 1), "mttr_minutes": _round(mttr, 1),
        "target_minutes": target, "breaches": breaches,
        "credit_pct": credit, "meets_sla": not breaches and availability >= 99.9,
    }


def capacity_plan(sites: Optional[Iterable[Any]] = None, gos: float = 0.01) -> Dict[str, Any]:
    """Erlang-B dimensioning: channels needed per site for a target grade of service."""
    rows = [s for s in _as_list(sites) if isinstance(s, dict)]
    if not rows:
        return {"sites": 0, "note": "pass sites=[{name, busy_hour_erl}]"}
    target = min(0.5, max(1e-6, _f(gos, 0.01)))

    def erlang_b(load: float, channels: int) -> float:
        b = 1.0
        for c in range(1, channels + 1):
            b = (load * b) / (c + load * b)
        return b

    plan: List[Dict[str, Any]] = []
    for index, site in enumerate(rows):
        load = max(0.0, _f(site.get("busy_hour_erl"), 0.0))
        channels = 1
        while channels < 5000 and erlang_b(load, channels) > target:
            channels += 1
        plan.append({
            "site": str(site.get("name") or "site %d" % (index + 1)),
            "erlangs": _round(load, 2), "channels": channels,
            "blocking": _round(erlang_b(load, channels), 6),
            "efficiency_pct": _round(100.0 * load / channels, 1) if channels else 0.0,
        })
    plan.sort(key=lambda r: -r["channels"])
    return {
        "sites": len(plan), "gos": target,
        "total_channels": sum(r["channels"] for r in plan),
        "total_erlangs": _round(sum(r["erlangs"] for r in plan), 2),
        "plan": plan[:40],
    }


def cdr_plan(records: Optional[Iterable[Any]] = None, dedupe_window_s: float = 30.0,
             short_call_s: float = 10.0) -> Dict[str, Any]:
    """CDR hygiene: duplicates, zero/short calls, duration outliers and daily volume."""
    rows = [r for r in _as_list(records) if isinstance(r, dict)]
    if not rows:
        return {"records": 0, "note": "pass records=[{a, b, start, duration_s, cost}]"}
    window = max(0.0, _f(dedupe_window_s, 30.0))
    short = max(0.0, _f(short_call_s, 10.0))
    durations = [max(0.0, _f(r.get("duration_s"), 0.0)) for r in rows]
    keys: Dict[Tuple[str, str, float], int] = {}
    duplicates = 0
    for index, rec in enumerate(rows):
        key = (str(rec.get("a") or ""), str(rec.get("b") or ""), _round(_f(rec.get("start"), 0.0), 0))
        for existing, first in list(keys.items()):
            if (existing[0], existing[1]) == (key[0], key[1]) and abs(existing[2] - key[2]) <= window:
                duplicates += 1
                break
        else:
            keys[key] = index
    mean_d = _mean(durations)
    sd = _stdev(durations)
    outliers = [i for i, d in enumerate(durations) if sd and d > mean_d + 4 * sd]
    return {
        "records": len(rows), "duplicates": duplicates,
        "unique": len(rows) - duplicates,
        "zero_duration": sum(1 for d in durations if d == 0),
        "short_calls": sum(1 for d in durations if 0 < d <= short),
        "mean_duration_s": _round(mean_d, 2), "max_duration_s": _round(max(durations), 2),
        "outlier_rows": outliers[:20],
        "total_cost": _round(sum(_f(r.get("cost"), 0.0) for r in rows), 4),
        "asr_proxy_pct": _round(100.0 * sum(1 for d in durations if d > short) / len(rows), 2),
    }


# --------------------------------------------------------------------------- #
# aml-kyc
# --------------------------------------------------------------------------- #
def _jaro(a: str, b: str) -> float:
    if a == b:
        return 1.0
    if not a or not b:
        return 0.0
    window = max(len(a), len(b)) // 2 - 1
    a_match = [False] * len(a)
    b_match = [False] * len(b)
    matches = 0
    for i, ch in enumerate(a):
        for j in range(max(0, i - window), min(len(b), i + window + 1)):
            if not b_match[j] and b[j] == ch:
                a_match[i] = b_match[j] = True
                matches += 1
                break
    if not matches:
        return 0.0
    t = 0
    k = 0
    for i in range(len(a)):
        if a_match[i]:
            while not b_match[k]:
                k += 1
            if a[i] != b[k]:
                t += 1
            k += 1
    transpositions = t / 2.0
    return (matches / len(a) + matches / len(b) + (matches - transpositions) / matches) / 3.0


def _jaro_winkler(a: str, b: str, prefix_scale: float = 0.1) -> float:
    j = _jaro(a, b)
    prefix = 0
    for ca, cb in zip(a, b):
        if ca != cb or prefix == 4:
            break
        prefix += 1
    return j + prefix * prefix_scale * (1 - j)


def _normalise_name(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9 ]+", " ", str(text or "").lower())
    return " ".join(cleaned.split())


def sanctions_match(name: str = "", candidates: Optional[Iterable[Any]] = None,
                    threshold: float = 0.85) -> Dict[str, Any]:
    """Fuzzy name screening against a sanctions/PEP candidate list (Jaro-Winkler)."""
    query = _normalise_name(name)
    if not query:
        return {"ok": False, "error": "name is required"}
    rows = _as_list(candidates)
    if not rows:
        return {"ok": False, "note": "pass candidates=[{name, list, id}] or plain names"}
    limit = min(0.999, max(0.5, _f(threshold, 0.85)))
    results: List[Dict[str, Any]] = []
    for raw in rows:
        label = str(raw.get("name") or "") if isinstance(raw, dict) else str(raw)
        score = _round(_jaro_winkler(query, _normalise_name(label)), 4)
        if score >= limit:
            entry = {"name": label, "score": score}
            if isinstance(raw, dict):
                entry["list"] = str(raw.get("list") or "")
                entry["id"] = str(raw.get("id") or "")
            results.append(entry)
    results.sort(key=lambda r: -r["score"])
    return {
        "query": query, "candidates": len(rows), "threshold": limit,
        "matches": len(results), "results": results[:20],
        "decision": "escalate" if results else "clear-at-this-threshold",
    }


def entity_risk_score(factors: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Weighted AML entity risk score (0-100) with the drivers that moved it."""
    data = {str(k): _f(v, 0.0) for k, v in (factors or {}).items()}
    if not data:
        return {"ok": False, "note": "pass factors={country_risk, product_risk, channel_risk, volume, adverse_media, pep}"}
    weights = {
        "country_risk": 0.25, "product_risk": 0.15, "channel_risk": 0.15,
        "customer_risk": 0.15, "adverse_media": 0.15, "pep": 0.15,
        "volume": 0.05, "cash_intensity": 0.10, "cross_border": 0.10,
    }
    total_weight = 0.0
    score = 0.0
    drivers: List[Dict[str, Any]] = []
    for key, raw in data.items():
        weight = weights.get(key, 0.05)
        value = raw if raw > 1 else raw * 100.0
        value = max(0.0, min(100.0, value))
        score += value * weight
        total_weight += weight
        drivers.append({"factor": key, "value": _round(value, 1), "weight": weight,
                        "contribution": _round(value * weight, 2)})
    score = score / total_weight if total_weight else 0.0
    drivers.sort(key=lambda d: -d["contribution"])
    band = "high" if score >= 70 else "medium" if score >= 40 else "low"
    return {
        "score": _round(score, 1), "band": band,
        "drivers": drivers[:6],
        "cdd": {"low": "standard CDD", "medium": "enhanced monitoring",
                "high": "EDD + senior sign-off"}[band],
        "review_days": {"low": 365, "medium": 180, "high": 90}[band],
    }


def transaction_monitor(transactions: Optional[Iterable[Any]] = None,
                        rules: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Apply structuring / velocity / round-amount / threshold rules to a transaction set."""
    rows = [t for t in _as_list(transactions) if isinstance(t, dict)]
    if not rows:
        return {"transactions": 0, "note": "pass transactions=[{id, amount, ts, counterparty, channel}]"}
    config = {str(r.get("name") or "").lower(): r for r in _as_list(rules) if isinstance(r, dict)}
    threshold = _f(config.get("threshold", {}).get("amount"), 10000.0)
    struct_count = int(_f(config.get("structuring", {}).get("count"), 3))
    struct_window = _f(config.get("structuring", {}).get("window_hours"), 24.0)
    velocity_limit = int(_f(config.get("velocity", {}).get("count"), 10))
    amounts = [_f(t.get("amount"), 0.0) for t in rows]
    alerts: List[Dict[str, Any]] = []
    for index, amount in enumerate(amounts):
        if amount >= threshold:
            alerts.append({"rule": "threshold", "row": index,
                           "detail": "amount %.2f >= %.2f" % (amount, threshold)})
    by_counterparty: Dict[str, List[Tuple[float, float]]] = {}
    for rec in rows:
        key = str(rec.get("counterparty") or "unknown")
        by_counterparty.setdefault(key, []).append((_f(rec.get("ts"), 0.0), _f(rec.get("amount"), 0.0)))
    for key, items in by_counterparty.items():
        items.sort()
        just_under = [amount for _ts, amount in items if threshold * 0.5 <= amount < threshold]
        if len(just_under) >= struct_count:
            alerts.append({"rule": "structuring", "counterparty": key,
                           "detail": "%d transfers just below %.0f" % (len(just_under), threshold)})
        for i in range(len(items) - velocity_limit + 1):
            window = items[i:i + velocity_limit]
            if (window[-1][0] - window[0][0]) <= struct_window * 3600:
                alerts.append({"rule": "velocity", "counterparty": key,
                               "detail": "%d transactions inside %.0f h" % (velocity_limit, struct_window)})
                break
    round_amount = sum(1 for a in amounts if a >= 1000 and a % 1000 == 0)
    return {
        "transactions": len(rows), "total_amount": _round(sum(amounts), 2),
        "alerts": alerts[:40], "alert_count": len(alerts),
        "round_amount_count": round_amount,
        "risk": "high" if len(alerts) >= 5 else "medium" if alerts else "low",
    }


# --------------------------------------------------------------------------- #
# dfir-forensics
# --------------------------------------------------------------------------- #
def _ts(value: Any) -> Optional[float]:
    try:
        return float(value)
    except (TypeError, ValueError):
        pass
    text = str(value or "").strip()
    if not text:
        return None
    text = text.replace("Z", "").replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            import datetime as _dt
            return _dt.datetime.strptime(text[: len(fmt) + 2].strip(), fmt).timestamp()
        except Exception:
            continue
    return None


def timeline_merge(events: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Merge heterogeneous forensic events into one sorted super-timeline."""
    rows = [e for e in _as_list(events) if isinstance(e, dict)]
    if not rows:
        return {"events": 0, "note": "pass events=[{ts, source, host, what}]"}
    parsed: List[Dict[str, Any]] = []
    bad = 0
    for index, event in enumerate(rows):
        stamp = _ts(event.get("ts"))
        if stamp is None:
            bad += 1
            continue
        parsed.append({
            "ts": stamp, "source": str(event.get("source") or "unknown"),
            "host": str(event.get("host") or ""), "what": str(event.get("what") or "")[:160],
            "row": index,
        })
    parsed.sort(key=lambda e: (e["ts"], e["source"]))
    gaps = [round(b["ts"] - a["ts"], 3) for a, b in zip(parsed, parsed[1:])]
    sources: Dict[str, int] = {}
    for event in parsed:
        sources[event["source"]] = sources.get(event["source"], 0) + 1
    return {
        "events": len(parsed), "unparsed": bad,
        "first": parsed[0]["ts"] if parsed else None,
        "last": parsed[-1]["ts"] if parsed else None,
        "span_s": _round(parsed[-1]["ts"] - parsed[0]["ts"], 3) if parsed else 0.0,
        "largest_gap_s": _round(max(gaps), 3) if gaps else 0.0,
        "sources": dict(sorted(sources.items(), key=lambda kv: -kv[1])),
        "timeline": parsed[:60],
    }


def artifact_triage(artifacts: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Rank forensic artefacts by volatility, investigative value and collection cost."""
    rows = [a for a in _as_list(artifacts) if isinstance(a, dict)]
    if not rows:
        return {"artifacts": 0, "note": "pass artifacts=[{name, volatility, value, size_mb}]"}
    scored: List[Dict[str, Any]] = []
    for index, item in enumerate(rows):
        volatility = max(1, min(5, int(_f(item.get("volatility"), 3))))
        value = max(1, min(5, int(_f(item.get("value"), 3))))
        size = max(0.0, _f(item.get("size_mb"), 0.0))
        cost = 1 + min(2.0, size / 1024.0)
        priority = (volatility * 0.5 + value * 0.5) / cost
        scored.append({
            "artifact": str(item.get("name") or "artifact %d" % (index + 1)),
            "volatility": volatility, "value": value, "size_mb": _round(size, 1),
            "priority": _round(priority, 3),
        })
    scored.sort(key=lambda r: -r["priority"])
    for rank, row in enumerate(scored, start=1):
        row["rank"] = rank
        row["collect"] = "first" if row["volatility"] >= 4 or rank <= 3 else "later"
    return {
        "artifacts": len(scored),
        "volatile_first": [r["artifact"] for r in scored if r["volatility"] >= 4],
        "order": [r["artifact"] for r in scored],
        "ranked": scored[:30],
        "total_size_mb": _round(sum(r["size_mb"] for r in scored), 1),
    }


def hash_manifest(entries: Optional[Iterable[Any]] = None,
                  expected: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Build/verify an integrity manifest from name+sha256 pairs (no file access)."""
    rows = [e for e in _as_list(entries) if isinstance(e, dict)]
    if not rows:
        return {"entries": 0, "note": "pass entries=[{path, sha256}]"}
    manifest = {}
    malformed = []
    for item in rows:
        path = str(item.get("path") or item.get("name") or "").strip()
        digest = str(item.get("sha256") or "").strip().lower()
        if not path or len(digest) != 64:
            malformed.append({"path": path or "(missing)", "sha256_len": len(digest)})
            continue
        manifest[path] = digest
    want = {}
    for item in _as_list(expected):
        if isinstance(item, dict):
            want[str(item.get("path") or "")] = str(item.get("sha256") or "").lower()
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            want[str(item[0])] = str(item[1]).lower()
    mismatched = {p: d for p, d in manifest.items() if p in want and want[p] != d}
    missing = [p for p in want if p not in manifest]
    extra = [p for p in manifest if want and p not in want]
    return {
        "entries": len(manifest), "malformed": malformed[:10],
        "unique": len(manifest), "duplicates": len(rows) - len(malformed) - len(manifest),
        "mismatched": mismatched, "missing": missing, "extra": extra,
        "ok": not malformed and not mismatched and not missing,
    }


# --------------------------------------------------------------------------- #
# defi-protocol
# --------------------------------------------------------------------------- #
def swap_quote(reserve_in: float = 0.0, reserve_out: float = 0.0,
               amount_in: float = 0.0, fee_bps: float = 30.0) -> Dict[str, Any]:
    """Constant-product (x*y=k) swap quote with fee and price impact."""
    r_in, r_out = _f(reserve_in), _f(reserve_out)
    amount = _f(amount_in)
    if r_in <= 0 or r_out <= 0 or amount <= 0:
        return {"error": "reserves and amount_in must be positive"}
    fee = max(0.0, min(1000.0, _f(fee_bps, 30.0))) / 10000.0
    net_in = amount * (1 - fee)
    out = (net_in * r_out) / (r_in + net_in)
    spot = r_out / r_in
    execution = out / amount if amount else 0.0
    impact = abs(execution - spot) / spot * 100.0 if spot else 0.0
    return {
        "amount_in": _round(amount, 8), "amount_out": _round(out, 8),
        "fee_amount": _round(amount * fee, 8),
        "spot_price": _round(spot, 8), "execution_price": _round(execution, 8),
        "price_impact_pct": _round(impact, 4),
        "k_before": _round(r_in * r_out, 4),
        "k_after": _round((r_in + net_in) * (r_out - out), 4),
        "warning": "impact above 5% — consider splitting the order" if impact > 5 else "",
    }


def il_estimate(price_ratio: float = 1.0, fee_apy: float = 0.0) -> Dict[str, Any]:
    """Impermanent loss for a 50/50 pool versus holding, with fee break-even."""
    ratio = max(1e-9, _f(price_ratio, 1.0))
    il = (2 * math.sqrt(ratio) / (1 + ratio) - 1) * 100.0
    break_even_days = None
    if fee_apy > 0:
        daily = fee_apy / 365.0
        break_even_days = _round(abs(il) / daily, 1) if daily else None
    return {
        "price_ratio": _round(ratio, 6), "il_pct": _round(il, 4),
        "hold_value_index": _round((1 + ratio) / 2, 6),
        "lp_value_index": _round(math.sqrt(ratio), 6),
        "fee_apy": _round(_f(fee_apy), 3), "break_even_days": break_even_days,
    }


def lp_metrics(reserve_a: float = 0.0, reserve_b: float = 0.0, price_a: float = 1.0,
               price_b: float = 1.0, lp_supply: float = 0.0) -> Dict[str, Any]:
    """Pool TVL, implied price, constant-product invariant and per-LP share."""
    ra, rb = _f(reserve_a), _f(reserve_b)
    pa, pb = _f(price_a, 1.0), _f(price_b, 1.0)
    supply = _f(lp_supply)
    if ra < 0 or rb < 0:
        return {"error": "reserves must be non-negative"}
    tvl = ra * pa + rb * pb
    implied = (rb * pb) / (ra * pa) if ra and pa else 0.0
    return {
        "k": _round(ra * rb, 6), "tvl": _round(tvl, 2),
        "implied_price_b_per_a": _round(implied, 8),
        "share_value": _round(tvl / supply, 8) if supply else None,
        "balanced": abs(ra * pa - rb * pb) / tvl < 0.02 if tvl else True,
        "reserve_ratio": _round(ra / rb, 6) if rb else None,
    }


# --------------------------------------------------------------------------- #
# zk-proofs
# --------------------------------------------------------------------------- #
def circuit_budget(constraints: int = 0, witness_size: int = 0, hash_count: int = 0) -> Dict[str, Any]:
    """Estimate proving cost for a circuit from constraint, witness and hash counts."""
    n = max(0, int(_f(constraints)))
    witness = max(0, int(_f(witness_size)))
    hashes = max(0, int(_f(hash_count)))
    if n == 0:
        return {"error": "constraints must be positive"}
    ms_per_mconstraint = 1200.0
    prove_s = (n / 1e6) * ms_per_mconstraint / 1000.0
    memory_mb = witness * 32 / 1e6 + n * 96 / 1e6
    setup_s = prove_s * 25.0
    if hashes > n // 100:
        warnings = ["hash gadgets dominate the constraint count — consider a cheaper hash"]
    else:
        warnings = []
    return {
        "constraints": n, "witness": witness, "hashes": hashes,
        "prove_seconds": _round(prove_s, 2), "setup_minutes": _round(setup_s / 60.0, 2),
        "prover_memory_mb": _round(memory_mb, 1),
        "degree_hint": 2 ** max(1, math.ceil(math.log2(max(2, n)))),
        "warnings": warnings,
    }


def proof_size_plan(scheme: str = "groth16", n_public: int = 1, curve: str = "bn254") -> Dict[str, Any]:
    """Approximate proof size and verification cost for common proving systems."""
    name = str(scheme or "groth16").lower().replace("-", "")
    publics = max(1, int(_f(n_public, 1)))
    curve_name = str(curve or "bn254").lower()
    scalar = 32
    base = {"groth16": 3 * 32 + 2 * 64, "plonk": 9 * scalar, "stark": 40 * 32,
            "halo2": 5 * scalar, "marinade": 6 * scalar, "nova": 12 * scalar}
    size = base.get(name, 4 * scalar) + (publics - 1) * scalar
    verify_ms = {"groth16": 2.0, "plonk": 4.0, "stark": 25.0, "halo2": 6.0}.get(name, 5.0)
    if curve_name not in ("bn254", "bls12-381", "bls12_381", "pasta", "goldilocks"):
        warnings = ["curve %s is uncommon — check verifier support on chain" % curve_name]
    else:
        warnings = []
    return {
        "scheme": name, "curve": curve_name, "public_inputs": publics,
        "proof_bytes": size, "verify_ms": _round(verify_ms * (1 + publics / 50.0), 2),
        "trusted_setup": name in ("groth16", "plonk"),
        "warnings": warnings,
    }


def setup_plan(scheme: str = "groth16", constraints: int = 0, ceremony: str = "ptau") -> Dict[str, Any]:
    """Plan a trusted setup / universal ceremony for a circuit size."""
    name = str(scheme or "groth16").lower()
    n = max(1, int(_f(constraints, 1)))
    power = max(12, math.ceil(math.log2(max(2, n))))
    phases = [
        {"phase": "circuit compile", "output": "r1cs + wasm", "risk": "low"},
        {"phase": "phase 1 (powers of tau)", "output": "ptau 2^%d" % power,
         "risk": "medium" if name in ("groth16", "plonk") else "n/a"},
        {"phase": "phase 2 (circuit specific)", "output": "zkey", "risk": "high" if name == "groth16" else "low"},
        {"phase": "verifier export", "output": "solidity verifier", "risk": "low"},
        {"phase": "audit + ceremony transcript", "output": "attestations", "risk": "high"},
    ]
    return {
        "scheme": name, "constraints": n, "ptau_power": power,
        "ceremony": str(ceremony or "ptau"),
        "phases": phases,
        "needs_phase2": name in ("groth16",),
        "universal": name in ("plonk", "halo2", "stark"),
    }


# --------------------------------------------------------------------------- #
# clinical-informatics
# --------------------------------------------------------------------------- #
def hl7_parse(message: str = "") -> Dict[str, Any]:
    """Parse an HL7 v2 pipe message into segments, fields and a few key values."""
    text = str(message or "").replace("\r\n", "\r").replace("\n", "\r").strip("\r")
    if not text:
        return {"ok": False, "error": "message is required"}
    segments: List[Dict[str, Any]] = []
    for raw in text.split("\r"):
        if not raw.strip():
            continue
        fields = raw.split("|")
        segments.append({"segment": fields[0], "fields": fields[1:]})
    names = [s["segment"] for s in segments]
    msh = next((s["fields"] for s in segments if s["segment"] == "MSH"), [])
    separators = {"field": "|", "component": "^", "repetition": "~", "escape": "\\", "subcomponent": "&"}
    warnings: List[str] = []
    if "MSH" not in names:
        warnings.append("no MSH segment — not a routable HL7 v2 message")
    elif len(msh) > 9:
        separators["component"] = (msh[0] or "^")[:1]
        separators["repetition"] = (msh[2] or "~")[:1]
    if "PID" not in names and any(n.startswith("ORU") for n in names):
        warnings.append("ORU without PID — patient identity must be resolved out of band")
    return {
        "ok": "MSH" in names,
        "segments": len(segments), "segment_names": names,
        "message_type": ((msh[8] if len(msh) > 8 else "").split("^")[0] if msh else ""),
        "control_id": msh[9] if len(msh) > 9 else "",
        "version": msh[11] if len(msh) > 11 else "",
        "separators": separators, "warnings": warnings,
        "parsed": segments[:20],
    }


def fhir_check(resource: Optional[Any] = None) -> Dict[str, Any]:
    """Check a FHIR resource for the fields a server or validator will demand."""
    data = resource if isinstance(resource, dict) else {}
    if not data:
        return {"ok": False, "error": "pass resource={resourceType: ...}"}
    kind = str(data.get("resourceType") or "")
    required = {
        "Patient": ["identifier", "name", "gender", "birthDate"],
        "Observation": ["status", "code", "subject"],
        "Encounter": ["status", "class", "subject"],
        "Condition": ["clinicalStatus", "code", "subject"],
        "MedicationRequest": ["status", "intent", "medication[x]", "subject"],
        "DiagnosticReport": ["status", "code", "subject"],
        "Bundle": ["type", "entry"],
    }
    need = required.get(kind, [])
    missing = [f for f in need if f not in data and not (f.endswith("[x]") and any(k.startswith(f[:-3]) for k in data))]
    warnings: List[str] = []
    if not kind:
        warnings.append("resourceType is required")
    if kind == "Bundle":
        entries = data.get("entry") or []
        if isinstance(entries, list) and not all(isinstance(e, dict) and "resource" in e for e in entries):
            warnings.append("Bundle.entry items must carry a resource")
    return {
        "resource_type": kind, "ok": bool(kind) and not missing,
        "required_for_type": need, "missing": missing, "warnings": warnings,
        "field_count": len(data),
    }


def dicom_plan(series: Optional[Iterable[Any]] = None,
               network_mbps: float = 100.0) -> Dict[str, Any]:
    """Size a DICOM transfer/archive job per modality and in total."""
    rows = [s for s in _as_list(series) if isinstance(s, dict)]
    if not rows:
        return {"series": 0, "note": "pass series=[{modality, instances, mb_each}]"}
    plan: List[Dict[str, Any]] = []
    total_mb = 0.0
    total_instances = 0
    link = max(0.1, _f(network_mbps, 100.0))
    for index, row in enumerate(rows):
        instances = max(0, int(_f(row.get("instances"), 0)))
        mb_each = max(0.0, _f(row.get("mb_each"), 0.5))
        size = instances * mb_each
        total_mb += size
        total_instances += instances
        plan.append({
            "modality": str(row.get("modality") or "OT"),
            "instances": instances, "mb": _round(size, 2),
            "transfer_s": _round(size * 8 / link, 1),
        })
    return {
        "series": len(plan), "instances": total_instances,
        "total_mb": _round(total_mb, 2), "total_gb": _round(total_mb / 1024.0, 3),
        "transfer_s": _round(total_mb * 8 / link, 1),
        "network_mbps": link,
        "plan": plan[:40],
        "archive_years_1tb": _round(1024.0 / total_mb * 1024, 1) if total_mb else None,
    }


def terminology_map(code: str = "", system: str = "", target: str = "snomed") -> Dict[str, Any]:
    """Plan a terminology crosswalk (ICD-10/SNOMED/LOINC/RxNorm) without inventing mappings."""
    value = str(code or "").strip()
    src = str(system or "").strip() or "unknown"
    dst = str(target or "snomed").strip().lower()
    if not value:
        return {"ok": False, "error": "code is required"}
    known = {"icd10", "icd-10", "snomed", "loinc", "rxnorm", "cpt", "hcpcs", "atc"}
    warnings: List[str] = []
    if src.lower() not in known:
        warnings.append("source system %r is not a recognised terminology id" % src)
    if dst not in known:
        warnings.append("target %r is not a recognised terminology id" % dst)
    normalised = re.sub(r"\s+", "", value.upper())
    strategy = ("direct map from the UMLS/Athena extract" if src.lower() != dst
                else "identity map")
    return {
        "ok": not warnings, "code": normalised, "source": src, "target": dst,
        "strategy": strategy, "warnings": warnings,
        "requires_license": dst in ("snomed", "loinc", "rxnorm"),
        "steps": ["resolve concept in source release",
                  "look up crosswalk (UMLS CUI or vendor extract)",
                  "review ambiguity with a clinician",
                  "version-pin the crosswalk and record provenance"],
    }


# --------------------------------------------------------------------------- #
# data-platform
# --------------------------------------------------------------------------- #
def partition_plan(rows_per_day: float = 1e6, bytes_per_row: float = 500.0,
                   target_file_mb: float = 256.0, days: int = 30,
                   partitions_per_day: int = 1) -> Dict[str, Any]:
    """Size partitions and files for a table (lakehouse / warehouse layout)."""
    rows = max(0.0, _f(rows_per_day, 1e6))
    width = max(1.0, _f(bytes_per_row, 500.0))
    target = max(1.0, _f(target_file_mb, 256.0)) * 1024 * 1024
    horizon = max(1, int(_f(days, 30)))
    per_day = max(1, min(96, int(_f(partitions_per_day, 1))))
    day_bytes = rows * width
    part_bytes = day_bytes / per_day
    files_per_part = max(1, int(math.ceil(part_bytes / target)))
    small = part_bytes / files_per_part < target * 0.25
    return {
        "rows_per_day": int(rows), "bytes_per_row": width,
        "day_gb": _round(day_bytes / 1e9, 3),
        "partitions": horizon * per_day, "partition_gb": _round(part_bytes / 1e9, 4),
        "files_per_partition": files_per_part,
        "total_files": horizon * per_day * files_per_part,
        "total_gb": _round(day_bytes * horizon / 1e9, 2),
        "warnings": (["partitions are far below the target file size — coarser partitioning is cheaper"]
                     if small else []),
    }


def compaction_plan(files: Optional[Iterable[Any]] = None,
                    target_file_mb: float = 256.0) -> Dict[str, Any]:
    """Batch small files into compaction jobs of a target size."""
    rows = [f for f in _as_list(files) if isinstance(f, dict)]
    sizes = sorted((max(0.0, _f(f.get("bytes"), _f(f.get("size_mb"), 0.0) * 1024 * 1024)) for f in rows), reverse=True)
    if not sizes:
        return {"files": 0, "note": "pass files=[{bytes}] or [{size_mb}]"}
    target = max(1.0, _f(target_file_mb, 256.0)) * 1024 * 1024
    small = [s for s in sizes if s < target / 4]
    batches: List[List[float]] = []
    current: List[float] = []
    running = 0.0
    for size in small:
        current.append(size)
        running += size
        if running >= target:
            batches.append(current)
            current, running = [], 0.0
    if current:
        batches.append(current)
    return {
        "files": len(sizes), "small_files": len(small),
        "small_bytes_gb": _round(sum(small) / 1e9, 3),
        "total_gb": _round(sum(sizes) / 1e9, 3),
        "batches": len(batches), "target_mb": target / 1024 / 1024,
        "largest_batch_files": max((len(b) for b in batches), default=0),
        "recommendation": ("compact now" if len(small) > max(10, len(sizes) * 0.3)
                           else "layout is healthy"),
    }


def table_design(queries: Optional[Iterable[Any]] = None, format: str = "iceberg",
                 cardinality: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Recommend partition/sort keys from column usage in real queries."""
    rows = _as_list(queries)
    if not rows:
        return {"queries": 0, "note": "pass queries=[{columns: [..], filters: [..]}]"}
    filter_hits: Dict[str, int] = {}
    join_hits: Dict[str, int] = {}
    for raw in rows:
        query = raw if isinstance(raw, dict) else {"filters": [str(raw)]}
        for col in _as_list(query.get("filters")):
            filter_hits[str(col)] = filter_hits.get(str(col), 0) + 1
        for col in _as_list(query.get("joins")):
            join_hits[str(col)] = join_hits.get(str(col), 0) + 1
    card = {str(k): _f(v, 0.0) for k, v in (cardinality or {}).items()}
    ranked = sorted(filter_hits.items(), key=lambda kv: (-kv[1], kv[0]))
    partition_keys = [c for c, _n in ranked if c in card and card[c] <= 5000][:2]
    sort_keys = [c for c, _n in sorted(join_hits.items(), key=lambda kv: (-kv[1], kv[0]))][:3]
    warnings: List[str] = []
    if not partition_keys:
        warnings.append("no low-cardinality filter column — consider a date bucket or skip partitioning")
    if len(partition_keys) > 1 and card.get(partition_keys[0], 0) * card.get(partition_keys[1], 1) > 100000:
        warnings.append("partition grain is too fine — pruning gains will not repay file overhead")
    return {
        "queries": len(rows), "format": str(format or "iceberg"),
        "partition_by": partition_keys, "sort_by": sort_keys or [c for c, _ in ranked][:3],
        "filter_hits": dict(sorted(filter_hits.items(), key=lambda kv: -kv[1])[:8]),
        "warnings": warnings,
    }


def query_cost(bytes_scanned: float = 0.0, price_per_tb: float = 5.0) -> Dict[str, Any]:
    """Estimate warehouse scan cost and the saving from pruning."""
    scanned = max(0.0, _f(bytes_scanned, 0.0))
    price = max(0.0, _f(price_per_tb, 5.0))
    tb = scanned / 1e12
    return {
        "bytes_scanned": int(scanned), "tb_scanned": _round(tb, 6),
        "price_per_tb": price, "cost": _round(tb * price, 6),
        "cost_per_1000_runs": _round(tb * price * 1000, 2),
        "pruning_50pct_saves": _round(tb * price * 0.5, 6),
        "note": "scan-based pricing rewards partitioning and column pruning",
    }


# --------------------------------------------------------------------------- #
# geo-spatial
# --------------------------------------------------------------------------- #
def tile_index(bbox: Optional[Iterable[Any]] = None, zoom: int = 10) -> Dict[str, Any]:
    """Slippy-map tile range and count for a bounding box at a zoom level."""
    box = _nums(bbox)
    if len(box) != 4:
        return {"ok": False, "note": "pass bbox=[west, south, east, north]"}
    west, south, east, north = box
    z = max(0, min(22, int(_f(zoom, 10))))
    n = 2 ** z

    def xtile(lon: float) -> int:
        return int((lon + 180.0) / 360.0 * n)

    def ytile(lat: float) -> int:
        lat = max(-85.05112878, min(85.05112878, lat))
        rad = math.radians(lat)
        return int((1.0 - math.asinh(math.tan(rad)) / math.pi) / 2.0 * n)

    x0, x1 = sorted((xtile(west), xtile(east)))
    y0, y1 = sorted((ytile(south), ytile(north)))
    return {
        "ok": True, "zoom": z, "x_range": [x0, x1], "y_range": [y0, y1],
        "tiles": (x1 - x0 + 1) * (y1 - y0 + 1),
        "tile_size_deg": _round(360.0 / n, 6),
        "template": "https://tile.openstreetmap.org/%d/{%d}/{%d}.png" % (z, z, z),
    }


def geojson_check(geojson: Optional[Any] = None) -> Dict[str, Any]:
    """Structural check of a GeoJSON object: types, coordinates and bbox."""
    data = geojson if isinstance(geojson, dict) else {}
    if not data:
        return {"ok": False, "error": "pass geojson={type, features|coordinates}"}
    kind = str(data.get("type") or "")
    valid_types = {"FeatureCollection", "Feature", "Point", "MultiPoint", "LineString",
                   "MultiLineString", "Polygon", "MultiPolygon", "GeometryCollection"}
    problems: List[str] = []
    if kind not in valid_types:
        problems.append("unknown GeoJSON type %r" % kind)
    coords: List[Tuple[float, float]] = []

    def walk(node: Any) -> None:
        if isinstance(node, (list, tuple)):
            if len(node) >= 2 and all(isinstance(v, (int, float)) for v in node[:2]):
                coords.append((float(node[0]), float(node[1])))
            else:
                for child in node:
                    walk(child)
        elif isinstance(node, dict):
            if "coordinates" in node:
                walk(node["coordinates"])
            for feature in _as_list(node.get("features")):
                walk(feature)
            if isinstance(node.get("geometry"), dict):
                walk(node["geometry"])

    walk(data)
    out_of_range = [c for c in coords if not (-180 <= c[0] <= 180 and -90 <= c[1] <= 90)]
    if out_of_range:
        problems.append("%d coordinates outside lon/lat range" % len(out_of_range))
    bbox = None
    if coords:
        bbox = [min(c[0] for c in coords), min(c[1] for c in coords),
                max(c[0] for c in coords), max(c[1] for c in coords)]
    features = _as_list(data.get("features"))
    return {
        "type": kind, "features": len(features), "positions": len(coords),
        "bbox": [_round(v, 6) for v in bbox] if bbox else None,
        "problems": problems, "ok": not problems,
    }


def reproject_plan(src_crs: str = "EPSG:4326", dst_crs: str = "EPSG:3857",
                   n_points: int = 1000) -> Dict[str, Any]:
    """Plan a CRS transformation: method, distortion note and batching advice."""
    src = str(src_crs or "EPSG:4326").upper()
    dst = str(dst_crs or "EPSG:3857").upper()
    points = max(0, int(_f(n_points, 1000)))
    geographic = ("4326", "4258", "4269")
    projected = ("3857", "3035", "27700", "2154", "326", "327")
    warnings: List[str] = []
    if src == dst:
        return {"src": src, "dst": dst, "transform": "identity", "points": points,
                "warnings": ["source and target CRS are identical — no work needed"]}
    if any(t in src for t in geographic) and any(t in dst for t in projected):
        method = "geographic to projected (proj pipeline with datum shift)"
    elif any(t in src for t in projected) and any(t in dst for t in geographic):
        method = "projected to geographic (inverse pipeline)"
    else:
        method = "CRS to CRS via common geographic base"
    if dst.endswith("3857"):
        warnings.append("EPSG:3857 distorts area and distance away from the equator — use a local UTM for measurement")
    if points > 5_000_000:
        warnings.append("large point count — transform in chunks or in the database, not in memory")
    return {
        "src": src, "dst": dst, "method": method, "points": points,
        "axis_order_warning": ("EPSG:4326 is lat/lon in some tools — confirm axis order" if "4326" in (src, dst) else ""),
        "warnings": warnings, "chunk_size": 100_000 if points > 100_000 else points,
    }


# --------------------------------------------------------------------------- #
# precision-ag
# --------------------------------------------------------------------------- #
def field_coverage(points: Optional[Iterable[Any]] = None,
                   swath_width_m: float = 12.0) -> Dict[str, Any]:
    """Estimate worked area, overlap and efficiency from an as-applied point trail."""
    rows = [p for p in _as_list(points) if isinstance(p, dict)]
    pts = [(_f(p.get("x")), _f(p.get("y"))) for p in rows]
    if len(pts) < 2:
        return {"points": len(pts), "note": "pass points=[{x,y}] along the pass"}
    width = max(0.1, _f(swath_width_m, 12.0))
    path = 0.0
    overlapped = 0.0
    for a, b in zip(pts, pts[1:]):
        step = math.dist(a, b)
        path += step
        if step < width * 0.5:
            overlapped += step
    swept = path * width
    net = (path - overlapped) * width
    return {
        "points": len(pts), "path_m": _round(path, 1),
        "swath_m": width, "swept_ha": _round(swept / 10000.0, 3),
        "estimated_ha": _round(net / 10000.0, 3),
        "overlap_pct": _round(100.0 * overlapped / path, 2) if path else 0.0,
        "efficiency": _round(net / swept, 3) if swept else 0.0,
        "warnings": (["overlap above 10% — guidance spacing looks too tight"] if path and overlapped / path > 0.1 else []),
    }


def spray_plan(area_ha: float = 0.0, rate_l_ha: float = 200.0, tank_l: float = 3000.0,
               speed_kmh: float = 12.0, swath_m: float = 24.0) -> Dict[str, Any]:
    """Plan a spraying job: product volume, tank loads and working time."""
    area = max(0.0, _f(area_ha, 0.0))
    rate = max(0.0, _f(rate_l_ha, 200.0))
    tank = max(1.0, _f(tank_l, 3000.0))
    speed = max(0.5, _f(speed_kmh, 12.0))
    width = max(0.5, _f(swath_m, 24.0))
    if area <= 0:
        return {"ok": False, "error": "area_ha must be positive"}
    volume = area * rate
    loads = math.ceil(volume / tank)
    covered_per_tank = tank / rate if rate else 0.0
    ha_per_hour = speed * width / 10.0
    hours = area / ha_per_hour if ha_per_hour else 0.0
    return {
        "ok": True, "area_ha": _round(area, 2), "rate_l_ha": rate,
        "total_litres": _round(volume, 1), "tank_l": tank,
        "tank_loads": loads, "ha_per_tank": _round(covered_per_tank, 2),
        "ha_per_hour": _round(ha_per_hour, 2), "field_hours": _round(hours, 2),
        "refill_overhead_hours": _round(loads * 0.25, 2),
        "total_hours": _round(hours + loads * 0.25, 2),
        "warnings": (["tank too small for the field — expect many refills"] if loads > 10 else []),
    }


def isobus_plan(implements: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Plan the ISOBUS (ISO 11783) message set for a machine/implement combination."""
    rows = [i for i in _as_list(implements) if isinstance(i, dict)]
    if not rows:
        return {"implements": 0, "note": "pass implements=[{name, type, sections, rate_control}]"}
    messages = ["AUTHORIZATION", "REQUEST/ACKNOWLEDGE (ISO 11783-7)"]
    plan: List[Dict[str, Any]] = []
    for index, item in enumerate(rows):
        sections = max(1, int(_f(item.get("sections"), 1)))
        kind = str(item.get("type") or "sprayer")
        plan.append({
            "implement": str(item.get("name") or "impl %d" % (index + 1)),
            "type": kind, "sections": sections,
            "messages": ["TC-SC (task controller)", "Section Control (ISOBUS SC)"]
                         + (["Rate Control (ISOBUS RC)"] if item.get("rate_control") else [])
                         + (["Geo Location (ISOBUS GEO)"] if kind in ("seeder", "sprayer") else []),
            "can_load_pct": _round(min(100.0, 8.0 * sections / 2.0), 1),
        })
    for row in plan:
        for name in row["messages"]:
            if name not in messages:
                messages.append(name)
    return {
        "implements": len(plan), "messages": messages,
        "total_sections": sum(p["sections"] for p in plan),
        "plan": plan,
        "warnings": (["more than 32 sections — split across two task controllers"] if sum(p["sections"] for p in plan) > 32 else []),
    }


# --------------------------------------------------------------------------- #
# bim-plm
# --------------------------------------------------------------------------- #
def model_check(elements: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """QA an IFC/BIM element set: duplicate GUIDs, missing properties, empty geometry."""
    rows = [e for e in _as_list(elements) if isinstance(e, dict)]
    if not rows:
        return {"elements": 0, "note": "pass elements=[{guid, type, properties, volume_m3}]"}
    seen: Dict[str, int] = {}
    duplicates: List[str] = []
    missing_props = 0
    no_geometry = 0
    types: Dict[str, int] = {}
    for element in rows:
        guid = str(element.get("guid") or element.get("global_id") or "").strip()
        if guid:
            if guid in seen:
                duplicates.append(guid)
            seen[guid] = seen.get(guid, 0) + 1
        kind = str(element.get("type") or element.get("ifc_type") or "unknown")
        types[kind] = types.get(kind, 0) + 1
        props = element.get("properties")
        if not isinstance(props, dict) or not props:
            missing_props += 1
        if _f(element.get("volume_m3"), -1) < 0:
            no_geometry += 1
    issues = len(duplicates) + missing_props + no_geometry
    return {
        "elements": len(rows), "unique_guids": len(seen),
        "duplicate_guids": duplicates[:20], "missing_properties": missing_props,
        "no_geometry": no_geometry, "types": dict(sorted(types.items(), key=lambda kv: -kv[1])[:10]),
        "issues": issues, "pass_rate": _round(1 - issues / max(1, len(rows) * 3), 3),
        "ok": issues == 0,
    }


def quantity_takeoff(elements: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Aggregate quantities by material/type for a bill of quantities."""
    rows = [e for e in _as_list(elements) if isinstance(e, dict)]
    if not rows:
        return {"elements": 0, "note": "pass elements=[{type, material, volume_m3, area_m2, length_m}]"}
    by_material: Dict[str, Dict[str, float]] = {}
    for element in rows:
        key = str(element.get("material") or element.get("type") or "unspecified")
        bucket = by_material.setdefault(key, {"volume_m3": 0.0, "area_m2": 0.0, "length_m": 0.0, "count": 0.0})
        bucket["volume_m3"] += _f(element.get("volume_m3"), 0.0)
        bucket["area_m2"] += _f(element.get("area_m2"), 0.0)
        bucket["length_m"] += _f(element.get("length_m"), 0.0)
        bucket["count"] += 1
    totals = {key: _round(sum(b[key] for b in by_material.values()), 2)
              for key in ("volume_m3", "area_m2", "length_m", "count")}
    return {
        "elements": len(rows), "materials": len(by_material), "totals": totals,
        "by_material": {k: {kk: _round(vv, 3) for kk, vv in v.items()}
                        for k, v in sorted(by_material.items(), key=lambda kv: -kv[1]["volume_m3"])[:20]},
    }


def handover_plan(deliverables: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Check a BIM handover (COBie/BCF/IFC) deliverable list against what is due."""
    rows = [d for d in _as_list(deliverables) if isinstance(d, dict)]
    standard = ["IFC model", "COBie spreadsheet", "BCF issues", "as-built drawings",
                "asset register", "O&M manuals", "room data sheets"]
    if not rows:
        rows = [{"name": name, "status": "missing"} for name in standard]
    ready, partial, missing = [], [], []
    for item in rows:
        status = str(item.get("status") or "missing").lower()
        name = str(item.get("name") or "deliverable")
        if status in ("done", "ready", "approved", "issued"):
            ready.append(name)
        elif status in ("wip", "partial", "draft", "in progress"):
            partial.append(name)
        else:
            missing.append(name)
    names = {str(d.get("name") or "") for d in rows}
    absent = [s for s in standard if s not in names]
    return {
        "deliverables": len(rows), "ready": ready, "partial": partial, "missing": missing,
        "standard_not_listed": absent,
        "completion_pct": _round(100.0 * (len(ready) + 0.5 * len(partial)) / max(1, len(rows)), 1),
        "ok": not missing,
    }


# --------------------------------------------------------------------------- #
# weather-climate
# --------------------------------------------------------------------------- #
def grib_plan(messages: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Inventory a GRIB/NetCDF message list: variables, levels, steps and size."""
    rows = [m for m in _as_list(messages) if isinstance(m, dict)]
    if not rows:
        return {"messages": 0, "note": "pass messages=[{variable, level, step, bytes}]"}
    variables: Dict[str, int] = {}
    levels: set = set()
    steps: set = set()
    total = 0.0
    for message in rows:
        var = str(message.get("variable") or message.get("param") or "unknown")
        variables[var] = variables.get(var, 0) + 1
        if message.get("level") is not None:
            levels.add(str(message.get("level")))
        if message.get("step") is not None:
            steps.add(str(message.get("step")))
        total += _f(message.get("bytes"), 0.0)
    return {
        "messages": len(rows), "variables": dict(sorted(variables.items(), key=lambda kv: -kv[1])),
        "levels": sorted(levels), "steps": sorted(steps),
        "total_gb": _round(total / 1e9, 3),
        "subset_hint": ("request only %s at %s to cut volume"
                        % (",".join(sorted(variables)[:3]), ",".join(sorted(levels)[:3])) if variables else ""),
    }


def station_qc(observations: Optional[Iterable[Any]] = None,
               limits: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Quality-control an observation series: range, spike, stuck-sensor and gaps."""
    rows = [o for o in _as_list(observations) if isinstance(o, dict)]
    values = _nums([o.get("value") for o in rows])
    if len(values) < 3:
        return {"observations": len(values), "note": "need at least three observations"}
    bounds = limits or {}
    low = _f(bounds.get("min"), -90.0)
    high = _f(bounds.get("max"), 60.0)
    mu, sd = _mean(values), _stdev(values)
    out_of_range = [i for i, v in enumerate(values) if v < low or v > high]
    spikes = [i for i, v in enumerate(values) if sd and abs(v - mu) > 4 * sd]
    stuck = 0
    run = 1
    longest_run = 1
    for a, b in zip(values, values[1:]):
        run = run + 1 if a == b else 1
        longest_run = max(longest_run, run)
    stuck = longest_run if longest_run >= 5 else 0
    gaps = []
    prev = None
    for obs in rows:
        stamp = _ts(obs.get("ts"))
        if stamp is not None and prev is not None:
            gaps.append(stamp - prev)
        if stamp is not None:
            prev = stamp
    return {
        "observations": len(values), "mean": _round(mu, 3), "sd": _round(sd, 3),
        "out_of_range": out_of_range[:20], "spikes": spikes[:20],
        "longest_repeat": longest_run, "stuck_sensor": bool(stuck),
        "max_gap_s": _round(max(gaps), 1) if gaps else None,
        "flags": len(out_of_range) + len(spikes) + (1 if stuck else 0),
        "ok": not out_of_range and not spikes and not stuck,
    }


def forecast_verify(forecast: Optional[Iterable[Any]] = None,
                    observed: Optional[Iterable[Any]] = None) -> Dict[str, Any]:
    """Score a forecast against observations: MAE, RMSE, bias and hit rate."""
    pairs: List[Tuple[float, float]] = []
    for raw in _as_list(forecast):
        if isinstance(raw, dict) and raw.get("observed") is not None:
            pairs.append((_f(raw.get("value")), _f(raw.get("observed"))))
        elif isinstance(raw, (list, tuple)) and len(raw) >= 2:
            pairs.append((_f(raw[0]), _f(raw[1])))
    if not pairs:
        obs = _nums(observed)
        fc = _nums(forecast)
        pairs = list(zip(fc, obs))
    if len(pairs) < 2:
        return {"pairs": len(pairs), "note": "pass forecast=[{value, observed}]"}
    errors = [f - o for f, o in pairs]
    mae = _mean([abs(e) for e in errors])
    rmse = math.sqrt(_mean([e * e for e in errors]))
    bias = _mean(errors)
    hits = sum(1 for f, o in pairs if abs(f - o) <= max(1.0, 0.1 * abs(o)))
    corr_num = sum((f - _mean([p[0] for p in pairs])) * (o - _mean([p[1] for p in pairs])) for f, o in pairs)
    denom = math.sqrt(sum((f - _mean([p[0] for p in pairs])) ** 2 for f, _ in pairs)
                      * sum((o - _mean([p[1] for p in pairs])) ** 2 for _, o in pairs))
    return {
        "pairs": len(pairs), "mae": _round(mae, 3), "rmse": _round(rmse, 3),
        "bias": _round(bias, 3), "hit_rate": _round(hits / len(pairs), 3),
        "correlation": _round(corr_num / denom, 4) if denom else None,
        "verdict": ("good" if rmse < 1.0 else "usable" if rmse < 3.0 else "poor"),
    }


# --------------------------------------------------------------------------- #
# scholarly-publishing
# --------------------------------------------------------------------------- #
def doi_normalize(doi: str = "") -> Dict[str, Any]:
    """Normalise a DOI and produce its resolver + metadata API links."""
    raw = str(doi or "").strip()
    if not raw:
        return {"ok": False, "error": "doi is required"}
    cleaned = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", raw, flags=re.I).strip()
    cleaned = cleaned.strip().rstrip(".")
    valid = bool(re.match(r"^10\.\d{4,9}/\S+$", cleaned))
    return {
        "ok": valid, "doi": cleaned, "input": raw,
        "resolver": "https://doi.org/" + cleaned,
        "content_negotiation": "https://doi.org/" + cleaned + "  (Accept: application/vnd.citationstyles.csl+json)",
        "crossref_api": "https://api.crossref.org/works/" + cleaned,
        "warnings": [] if valid else ["does not look like a DOI (10.<registrant>/<suffix>)"],
    }


def citation_parse(text: str = "") -> Dict[str, Any]:
    """Parse one reference string into author/year/title/venue candidates."""
    raw = " ".join(str(text or "").split())
    if len(raw) < 10:
        return {"ok": False, "error": "reference text is too short"}
    year = re.search(r"\b(1[6-9]\d{2}|20\d{2})\b", raw)
    doi = re.search(r"10\.\d{4,9}/[^\s,;]+", raw)
    quoted = re.search(r"[\"“](.+?)[\"”]", raw)
    authors = re.split(r"\s+and\s+|;\s*", raw.split(year.group(0))[0].strip(" .,()")) if year else []
    title = quoted.group(1) if quoted else ""
    if not title:
        chunks = [c.strip(" .") for c in raw.split(".") if len(c.strip()) > 12]
        title = chunks[0] if chunks else ""
    return {
        "ok": bool(year or doi), "year": int(year.group(0)) if year else None,
        "doi": doi.group(0).rstrip(".") if doi else "",
        "title": title[:200],
        "authors": [a.strip() for a in authors if a.strip()][:10],
        "venue": (re.search(r"(Journal|Proceedings|Conference|arXiv)[^,]*", raw).group(0)[:120]
                  if re.search(r"(Journal|Proceedings|Conference|arXiv)[^,]*", raw) else ""),
        "has_doi": bool(doi),
    }


def metadata_check(record: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Check a Crossref/DataCite-style record for the fields a DOI needs."""
    data = record if isinstance(record, dict) else {}
    if not data:
        return {"ok": False, "error": "pass record={title, creators, ...}"}
    kind = str(data.get("type") or data.get("resourceType") or "journal-article").lower()
    core = ["title", "creators", "publicationYear", "publisher", "type"]
    dataset_extra = ["descriptions", "subjects"]
    missing = [f for f in core if not data.get(f) and not (f == "publicationYear" and data.get("issued"))]
    if kind in ("dataset", "software"):
        missing += [f for f in dataset_extra if not data.get(f)]
    creators = data.get("creators") or data.get("authors") or []
    orcids = 0
    for person in _as_list(creators):
        if isinstance(person, dict) and (person.get("ORCID") or person.get("orcid")):
            orcids += 1
    warnings: List[str] = []
    if creators and orcids == 0:
        warnings.append("no ORCID on any creator — add them for disambiguation")
    title = data.get("title")
    if isinstance(title, list):
        title = title[0] if title else ""
    if isinstance(title, str) and title and title == title.upper() and len(title) > 20:
        warnings.append("title is all caps — most indexes prefer sentence case")
    return {
        "type": kind, "ok": not missing, "missing": missing,
        "creators": len(_as_list(creators)),
        "orcid_coverage": _round(orcids / max(1, len(_as_list(creators))), 3),
        "has_doi": bool(data.get("DOI") or data.get("doi")),
        "warnings": warnings,
    }


__all__ = [name for name in list(globals()) if callable(globals()[name]) and not name.startswith("_")]
