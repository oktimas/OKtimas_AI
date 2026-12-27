"""Science / HPC implementations for the #920 wave (house code, offline).

This module is the science layer of Hassan's seventh integration list — the
OpenMPI / PETSc / Kokkos / OpenFOAM / WRF / astropy / RDKit / Box2D class of
repositories.  Domains backed here:

    hpc                  rank_map, comm_plan, scaling_model, build_matrix
    sparse-solver        solver_plan, precond_plan, sparsity_check, fill_estimate
    graph-partitioning   partition_plan, partition_quality
    cfd                  mesh_quality, cfd_budget, stability_check, bc_check
    coastal-hydro        grid_plan, forcing_check, flood_scenario, sediment_budget
    astronomy            obs_plan, fov_plan, photometry_plan, spectra_plan
    gnss                 signal_plan, position_budget, acq_plan
    physics-engine       sim_plan, timestep_check, contact_budget
    cheminformatics      mol_check, smiles_stats, conformer_plan, descriptor_plan

Every operation is a deterministic plan, estimate or audit of the arguments the
caller supplies: exact arithmetic where the maths is closed-form (Courant
number, Amdahl speedup, hour angle, airmass, Lipinski counts, SMILES token
counts) and clearly-labelled house heuristics where the upstream tool would have
needed a real solver (fill factors, partition cut fractions, memory models).
Nothing here starts a solver, allocates a matrix, resolves a mesh, opens a FITS
file, contacts a GNSS receiver or parses an upstream library.

House code, stdlib only, offline.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any, Dict, List, Optional

from brain import repo_bridge as rb

_EPS = 1e-12
_G = 9.81


# --------------------------------------------------------------------------- #
# local helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    """List from None / list / tuple / set / JSON string / comma string."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if text[0] in "[{":
            try:
                parsed = json.loads(text)
            except Exception:
                parsed = None
            if isinstance(parsed, list):
                return parsed
            if isinstance(parsed, dict):
                return [parsed]
        return [part.strip() for part in text.split(",") if part.strip()]
    return [value]


def _int(value: Any, default: int = 0) -> int:
    """Best-effort int coercion (never raises)."""
    try:
        return int(float(value))
    except Exception:
        return default


def _num(value: Any, default: float = 0.0) -> float:
    """Best-effort finite float coercion (never raises)."""
    try:
        number = float(value)
    except Exception:
        return default
    if math.isnan(number) or math.isinf(number):
        return default
    return number


def _missing(what: str, example: Any) -> Dict[str, Any]:
    """Standard 'caller forgot the work item' payload."""
    return {"ok": False, "error": what + " required", "example": example}


def _r(value: Any, digits: int = 4) -> float:
    """Round to n places, mapping NaN/inf to 0.0 so payloads stay JSON-clean."""
    number = _num(value, 0.0)
    return round(number, digits)


def _div(num: Any, den: Any, default: float = 0.0) -> float:
    """Guarded division (zero/nan safe)."""
    d = _num(den, 0.0)
    if abs(d) < _EPS:
        return default
    return _num(num, 0.0) / d


def _nums(value: Any) -> List[float]:
    """Numeric list, dropping anything that is not a finite number."""
    return [_num(v, 0.0) for v in _as_list(value)]


def _bool(value: Any, default: bool = True) -> bool:
    """Tolerant boolean for JSON-ish callers ("false", 0, "no", ...)."""
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    text = str(value).strip().lower()
    if text in ("1", "true", "yes", "y", "on", "sym", "symmetric", "spd"):
        return True
    if text in ("0", "false", "no", "n", "off", "unsym", "unsymmetric", "general"):
        return False
    return default


def _prime_factors(n: int) -> List[int]:
    """Prime factorisation by trial division (n capped by the caller)."""
    if n < 2:
        return []
    out: List[int] = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def _balanced_grid(ranks: int, dims: int) -> List[int]:
    """Distribute the prime factors of `ranks` over `dims` slots, always into
    the currently smallest slot, then sort — product stays == ranks."""
    grid = [1] * dims
    for factor in sorted(_prime_factors(ranks), reverse=True):
        slot = min(range(dims), key=lambda k: (grid[k], k))
        grid[slot] *= factor
    return sorted(grid)


# =========================================================================== #
# hpc
# =========================================================================== #
def rank_map(ranks: Any = 1, dims: Any = 3) -> Dict[str, Any]:
    """Factor `ranks` into the most balanced `dims`-dimensional process grid.

    a*b*c <= ranks with the product maximised (which is always `ranks`, since
    every factor may be 1) and then the balance maximised, i.e. the
    factorisation whose longest/shortest side ratio is smallest.
    """
    n = rb.int_in(ranks, 1, 1_000_000, 1)
    d = rb.int_in(dims, 1, 4, 3)
    grid = _balanced_grid(n, d)
    used = 1
    for side in grid:
        used *= side
    wasted = max(0, n - used)
    efficiency = _div(used, n, 0.0)
    longest, shortest = max(grid), min(grid)
    balance = _div(longest, max(shortest, 1), 0.0)
    label = "x".join(str(s) for s in grid)
    if balance <= 2.5:
        verdict = "%d ranks -> %s grid (balanced, ratio %.2f)" % (n, label, balance)
    else:
        hint_m, hint_ratio, hint_label = n, balance, label
        for candidate in range(max(d, n - 8), n + 9):
            if candidate == n or candidate < d:
                continue
            guess = _balanced_grid(candidate, d)
            ratio = _div(max(guess), max(min(guess), 1), 0.0)
            if ratio < hint_ratio - 1e-9 and (ratio < balance * 0.8 or hint_m == n):
                hint_m, hint_ratio = candidate, ratio
                hint_label = "x".join(str(s) for s in guess)
        verdict = ("%d ranks -> %s grid is unbalanced (ratio %.2f); use %d ranks (%s) "
                   "or accept a partly idle grid" % (n, label, balance, hint_m, hint_label))
    return {
        "ok": True, "ranks": n, "dims": d, "grid": grid,
        "grid_label": "x".join(str(s) for s in grid),
        "used_ranks": used, "wasted_ranks": wasted,
        "efficiency": _r(efficiency), "balance_ratio": _r(balance),
        "rule": "product == ranks, then smallest longest/shortest side ratio",
        "verdict": verdict,
    }


def comm_plan(ranks: Any = 1, msg_mb: Any = 1.0, latency_us: Any = 2.0,
              bandwidth_gbs: Any = 25.0) -> Dict[str, Any]:
    """Estimate allreduce / allgather / broadcast cost for one message size.

    allreduce_ms = latency_ms*ceil(log2(ranks)) + (msg_mb*8/bandwidth_gbs)*1000
    (MB -> Mbit, divided by Gbit/s, times 1000 gives milliseconds).
    """
    n = rb.int_in(ranks, 1, 1_000_000, 1)
    msg = rb.clamp(msg_mb, 0.0, 1_000_000.0, 1.0)
    latency_ms = rb.clamp(latency_us, 0.0, 1_000_000.0, 2.0) / 1000.0
    bw = rb.clamp(bandwidth_gbs, 0.001, 100_000.0, 25.0)
    steps = 0 if n <= 1 else (n - 1).bit_length()

    def _ms(data_mb: float) -> float:
        return latency_ms * steps + _div(data_mb * 8.0, bw, 0.0) * 1000.0

    allreduce_ms = _ms(msg)
    allgather_ms = _ms(msg * _div(n - 1, n, 0.0))
    broadcast_ms = _ms(msg)
    transfer_ms = _div(msg * 8.0, bw, 0.0) * 1000.0
    latency_total = latency_ms * steps
    bytes_moved = int(max(0.0, 2.0 * (n - 1) * msg * 1_000_000.0))
    bottleneck = ("bandwidth-bound" if transfer_ms > latency_total
                  else "latency-bound" if latency_total > 0 else "no communication")
    verdict = ("%d ranks, %.3g MB: allreduce %.3f ms (%s)"
               % (n, msg, allreduce_ms, bottleneck))
    return {
        "ok": True, "ranks": n, "msg_mb": _r(msg), "latency_us": _r(latency_ms * 1000.0),
        "bandwidth_gbs": _r(bw), "steps": steps,
        "allreduce_ms": _r(allreduce_ms), "allgather_ms": _r(allgather_ms),
        "broadcast_ms": _r(broadcast_ms),
        "latency_component_ms": _r(latency_total),
        "transfer_component_ms": _r(transfer_ms),
        "bytes_moved": bytes_moved, "mb_moved": _r(bytes_moved / 1_000_000.0),
        "bottleneck": bottleneck,
        "rule": "alpha*log2(p) + msg/bw per collective; allgather ring carries (p-1)/p of msg",
        "verdict": verdict,
    }


def scaling_model(serial_frac: Any = 0.05, ranks: Any = None) -> Dict[str, Any]:
    """Amdahl and Gustafson speedup plus parallel efficiency per rank count."""
    frac = rb.clamp(serial_frac, 0.0, 1.0, 0.05)
    raw = _as_list(ranks)
    counts: List[int] = []
    for item in raw:
        value = _int(item, 0)
        if value > 0:
            counts.append(value)
    if not counts:
        counts = [1, 2, 4, 8, 16, 32, 64, 128]
    counts = sorted(set(counts))[:20]
    rows: List[Dict[str, Any]] = []
    first_below_half: Optional[int] = None
    for p in counts:
        p_eff = max(p, 1)
        speedup = _div(1.0, frac + _div(1.0 - frac, p_eff, 0.0), 0.0)
        efficiency = _div(speedup, p_eff, 0.0)
        gustafson = p_eff - frac * (p_eff - 1)
        rows.append({
            "ranks": p_eff,
            "speedup": _r(speedup),
            "efficiency": _r(efficiency),
            "gustafson_speedup": _r(gustafson),
            "efficiency_loss": _r(max(0.0, 1.0 - efficiency)),
        })
        if first_below_half is None and efficiency < 0.5:
            first_below_half = p_eff
    best = max(rows, key=lambda row: row["speedup"])
    verdict = ("serial fraction %.1f%%: peak speedup %.2fx (%d ranks); efficiency drops "
               "below 50%% at %s ranks"
               % (frac * 100.0, best["speedup"], best["ranks"],
                  first_below_half if first_below_half is not None else "never in range"))
    return {
        "ok": True, "serial_frac": _r(frac), "ranks": counts, "rows": rows,
        "gustafson_speedup": _r(rows[-1]["gustafson_speedup"]),
        "peak_speedup": _r(best["speedup"]),
        "half_efficiency_at": first_below_half,
        "rule": "Amdahl 1/(s + (1-s)/p), efficiency = speedup/p, Gustafson p - s(p-1)",
        "verdict": verdict,
    }


def build_matrix(compilers: Any = None, mpi: Any = None,
                 oses: Any = None) -> Dict[str, Any]:
    """Cartesian size + first rows of a compiler x MPI x OS build matrix."""
    compiler_names = [rb.clean(c, 40) for c in _as_list(compilers) if rb.clean(c, 40)]
    mpi_names = [rb.clean(m, 40) for m in _as_list(mpi) if rb.clean(m, 40)]
    os_names = [rb.clean(o, 40) for o in _as_list(oses) if rb.clean(o, 40)]
    if not compiler_names:
        compiler_names = ["gcc", "clang"]
    if not mpi_names:
        mpi_names = ["openmpi", "mpich"]
    if not os_names:
        os_names = ["linux", "macos", "windows"]
    combos: List[Dict[str, Any]] = []
    total = len(compiler_names) * len(mpi_names) * len(os_names)
    for comp in compiler_names:
        for mp in mpi_names:
            for os_name in os_names:
                if len(combos) < 20:
                    combos.append({"compiler": comp, "mpi": mp, "os": os_name})
    blob = " ".join(n.lower() for n in compiler_names)

    def _has(*keys: str) -> bool:
        return any(k in blob for k in keys)

    coverage = {
        "gcc": _has("gcc", "g++", "gfortran"),
        "clang": _has("clang", "llvm"),
        "intel": _has("intel", "icc", "icx", "ifort", "oneapi"),
        "nvhpc": _has("nvhpc", "nvc", "pgcc", "nvidia", "pgi"),
    }
    missing = [name for name, present in coverage.items() if not present]
    verdict = ("%d combination(s) from %d compiler(s) x %d MPI x %d OS; %s"
               % (total, len(compiler_names), len(mpi_names), len(os_names),
                  "all four toolchains covered"
                  if not missing else "not covered: " + ", ".join(missing)))
    return {
        "ok": True, "compilers": compiler_names, "mpi": mpi_names, "oses": os_names,
        "total_combinations": total, "listed": len(combos),
        "truncated": total > len(combos), "combinations": combos,
        "coverage": coverage, "missing_toolchains": missing,
        "rule": "one CI job per compiler x MPI x OS cell; 20 rows listed",
        "verdict": verdict,
    }


# =========================================================================== #
# sparse-solver
# =========================================================================== #
def solver_plan(n: Any = 1000, nnz: Any = None, symmetric: Any = True,
                backend: Any = "auto") -> Dict[str, Any]:
    """Memory model + direct-vs-iterative choice for an n x n sparse system."""
    size = rb.int_in(n, 1, 100_000_000, 1000)
    entries = rb.int_in(nnz, 1, 1_000_000_000, max(1, 7 * size)) if nnz is not None else 7 * size
    entries = max(entries, size)
    sym = _bool(symmetric, True)
    requested = rb.clean(backend or "auto", 20).lower() or "auto"
    density_pct = _div(entries, float(size) * float(size), 0.0) * 100.0
    direct_bytes = max(10.0 * entries * 8.0, 3.5 * float(size) ** 2 * 8.0)
    iterative_bytes = 12.0 * size * 8.0
    method = "direct" if (size <= 2500 or (size <= 5000 and density_pct > 1.0)) else "iterative"
    if requested in ("direct", "iterative"):
        method = requested
    if method == "direct":
        pick = "SuperLU" if size <= 5000 else "MUMPS"
        reason = ("small dense-enough system (%d unknowns, %.2f%% dense): one "
                  "factorisation beats tuning a Krylov solve" % (size, density_pct))
        if not sym:
            pick = "MUMPS"
            reason = "unsymmetric direct LU with static pivoting (MUMPS)"
    else:
        pick = "PETSc"
        reason = ("%d unknowns at %.4f%% density: matrix-free Krylov (GMRES) with an "
                  "algebraic multigrid preconditioner" % (size, density_pct))
        if sym:
            reason = ("%d unknowns at %.4f%% density: CG on a symmetric matrix with "
                      "an AMG preconditioner (PETSc)" % (size, density_pct))
    verdict = ("%s solve (%s) — direct %.1f MB vs iterative %.3f MB"
               % (method, pick, direct_bytes / 1_048_576.0, iterative_bytes / 1_048_576.0))
    return {
        "ok": True, "n": size, "nnz": entries, "symmetric": sym,
        "density_pct": _r(density_pct, 6), "requested_backend": requested,
        "method": method, "backend": pick, "reason": reason,
        "direct_memory_bytes": int(direct_bytes),
        "direct_memory_mb": _r(direct_bytes / 1_048_576.0),
        "iterative_memory_bytes": int(iterative_bytes),
        "iterative_memory_mb": _r(iterative_bytes / 1_048_576.0),
        "rule": "direct when n <= 5000 and density > 1%, else iterative Krylov",
        "verdict": verdict,
    }


def precond_plan(nnz: Any = 1000, kind: Any = "amg") -> Dict[str, Any]:
    """Memory / setup multipliers for the four house preconditioner families."""
    entries = rb.int_in(nnz, 1, 1_000_000_000, 1000)
    asked = rb.clean(kind or "amg", 20).lower() or "amg"
    multipliers = {"jacobi": 2.0, "ic": 3.0, "ilu": 4.0, "amg": 8.0}
    if asked not in multipliers:
        asked = "amg"
    base_bytes = entries * 8.0
    kinds: List[Dict[str, Any]] = []
    for name in ("jacobi", "ic", "ilu", "amg"):
        mult = multipliers[name]
        kinds.append({"kind": name, "multiplier": mult,
                      "memory_mb": _r(base_bytes * mult / 1_048_576.0),
                      "setup_cost": _r(mult)})
    if entries < 50_000:
        recommended = "jacobi"
        why = "tiny matrix: a scaling preconditioner already removes most of the error"
    elif entries < 1_000_000:
        recommended = "ilu"
        why = "mid-size matrix: incomplete LU buys the most per byte"
    else:
        recommended = "amg"
        why = "large matrix: AMG gives grid-independent convergence"
    chosen = next(row for row in kinds if row["kind"] == asked)
    verdict = ("%s requested (%.1f MB, setup x%.1f); house pick for %d nnz is %s — %s"
               % (asked, chosen["memory_mb"], chosen["multiplier"], entries,
                  recommended, why))
    return {
        "ok": True, "nnz": entries, "kind": asked, "requested": rb.clean(kind or "", 20),
        "multiplier": chosen["multiplier"], "memory_bytes": int(base_bytes * chosen["multiplier"]),
        "memory_mb": chosen["memory_mb"], "setup_cost": chosen["setup_cost"],
        "kinds": kinds, "recommended": recommended, "recommended_reason": why,
        "rule": "memory and setup cost both scale by the same per-kind multiplier",
        "verdict": verdict,
    }


def sparsity_check(n: Any = 1000, nnz: Any = None) -> Dict[str, Any]:
    """Density percentage, average entries per row and the structural class."""
    size = rb.int_in(n, 1, 100_000_000, 1000)
    entries = rb.int_in(nnz, 1, 1_000_000_000, 7 * size) if nnz is not None else 7 * size
    entries = max(entries, size)
    density_pct = _div(entries, float(size) * float(size), 0.0) * 100.0
    per_row = _div(entries, size, 0.0)
    if density_pct < 0.01:
        klass = "very-sparse"
    elif density_pct < 1.0:
        klass = "sparse"
    elif density_pct < 10.0:
        klass = "moderate"
    else:
        klass = "dense"
    advisory = {
        "very-sparse": "additive/AMG or matrix-free methods; do not materialise dense blocks",
        "sparse": "CSR + a Krylov solver is the right shape",
        "moderate": "profile before choosing; hybrid block CSR often wins",
        "dense": "dense BLAS/LAPACK is competitive here, sparse storage is waste",
    }[klass]
    verdict = ("%.4f%% density, %.1f entries/row -> %s; %s"
               % (density_pct, per_row, klass, advisory))
    return {
        "ok": True, "n": size, "nnz": entries, "density_pct": _r(density_pct, 6),
        "nnz_per_row": _r(per_row), "structural_class": klass, "advisory": advisory,
        "bytes_csr": int(entries * 12), "rule": "class by density: <0.01/<1/<10/dense",
        "verdict": verdict,
    }


def fill_estimate(n: Any = 1000, nnz: Any = None,
                  ordering: Any = "amd") -> Dict[str, Any]:
    """Fill-in factor per reordering -> post-factorisation nnz and extra memory."""
    size = rb.int_in(n, 1, 10_000_000, 1000)
    entries = rb.int_in(nnz, 1, 1_000_000_000, 7 * size) if nnz is not None else 7 * size
    entries = max(entries, size)
    asked = rb.clean(ordering or "amd", 20).lower() or "amd"
    factors = {"natural": 3.0, "rcm": 1.8, "amd": 1.5, "metis": 1.2}
    if asked not in factors:
        asked = "amd"
    table: List[Dict[str, Any]] = []
    for name, factor in sorted(factors.items(), key=lambda kv: kv[1]):
        filled = entries * factor
        table.append({"ordering": name, "fill_factor": factor,
                      "nnz_filled": int(filled),
                      "extra_bytes": int(max(0.0, filled - entries) * 8.0),
                      "extra_mb": _r(max(0.0, filled - entries) * 8.0 / 1_048_576.0)})
    chosen = next(row for row in table if row["ordering"] == asked)
    best = table[0]
    verdict = ("%s ordering: fill factor %.1f -> %.0f nnz (%.2f MB extra); best is %s "
               "(factor %.1f)" % (asked, chosen["fill_factor"], chosen["nnz_filled"],
                                  chosen["extra_mb"], best["ordering"], best["fill_factor"]))
    return {
        "ok": True, "n": size, "nnz": entries, "ordering": asked,
        "fill_factor": chosen["fill_factor"], "nnz_filled": chosen["nnz_filled"],
        "extra_bytes": chosen["extra_bytes"], "extra_mb": chosen["extra_mb"],
        "table": table, "best_ordering": best["ordering"],
        "rule": "filled nnz = nnz x ordering factor (8 bytes per new entry)",
        "verdict": verdict,
    }


# =========================================================================== #
# graph-partitioning
# =========================================================================== #
def partition_plan(n: Any = 1000, edges: Any = None, parts: Any = 8,
                   imbalance: Any = 0.03) -> Dict[str, Any]:
    """Vertex split, expected cut fraction and boundary traffic for a part count."""
    vertices = rb.int_in(n, 1, 1_000_000_000, 1000)
    part_count = rb.int_in(parts, 1, 1_000_000, 8)
    edge_count = rb.int_in(edges, 0, 1_000_000_000, 4 * vertices) if edges is not None else 4 * vertices
    tol = rb.clamp(imbalance, 0.0, 1.0, 0.03)
    avg_degree = _div(2.0 * edge_count, vertices, 0.0)
    per_part = _div(vertices, part_count, 0.0)
    cut_fraction = _div(1.0, math.sqrt(max(part_count, 1)), 1.0)
    cut_edges = edge_count * cut_fraction
    boundary_vertices = min(vertices, 2.0 * cut_edges)
    comm_bytes = 2.0 * boundary_vertices * 8.0
    capacity = per_part * (1.0 + tol)
    verdict = ("%d vertices / %d parts ~ %.1f each (cap %.1f at %.1f%% imbalance); "
               "expected cut %.1f%% of %d edges"
               % (vertices, part_count, per_part, capacity, tol * 100.0,
                  cut_fraction * 100.0, edge_count))
    return {
        "ok": True, "n": vertices, "edges": edge_count, "parts": part_count,
        "imbalance": _r(tol), "avg_degree": _r(avg_degree),
        "vertices_per_part": _r(per_part), "part_capacity": _r(capacity),
        "cut_fraction": _r(cut_fraction), "expected_cut_edges": _r(cut_edges),
        "boundary_vertices": _r(boundary_vertices),
        "comm_bytes": int(max(0.0, comm_bytes)),
        "comm_mb": _r(max(0.0, comm_bytes) / 1_048_576.0),
        "rule": "good partitioners cut ~1/sqrt(p) of edges; boundary traffic = 2*cut*8 B",
        "verdict": verdict,
    }


def partition_quality(part_sizes: Any = None, cut_edges: Any = None,
                      total_edges: Any = None) -> Dict[str, Any]:
    """Imbalance of the part sizes and the cut ratio of a finished partition."""
    sizes = [int(v) for v in _nums(part_sizes) if _num(v, 0.0) > 0]
    cuts = _num(cut_edges, -1.0)
    totals = _num(total_edges, -1.0)
    if not sizes and cuts < 0:
        return _missing("part_sizes or cut_edges",
                        {"part_sizes": [248, 251, 250, 251], "cut_edges": 120,
                         "total_edges": 2000})
    have_cut = cuts >= 0
    cut_ratio: Optional[float] = None
    if have_cut and totals > 0:
        cut_ratio = _div(cuts, totals, 0.0)
    imbalance: Optional[float] = None
    load_score: Optional[float] = None
    if sizes:
        avg = _div(sum(sizes), len(sizes), 0.0)
        imbalance = _div(max(sizes) - avg, avg, 0.0)
        load_score = rb.clamp(100.0 * (1.0 - imbalance), 0.0, 100.0)
    worst_imb = imbalance if imbalance is not None else 0.0
    worst_cut = cut_ratio if cut_ratio is not None else 0.0
    if worst_imb <= 0.03 and worst_cut <= 0.15:
        grade = "excellent"
    elif worst_imb <= 0.10:
        grade = "good"
    else:
        grade = "poor"
    parts_text = "%d parts" % len(sizes) if sizes else "sizes not supplied"
    cut_text = ("cut ratio %.2f%%" % (cut_ratio * 100.0) if cut_ratio is not None
                else "cut ratio unknown")
    verdict = "%s, %s -> %s partition" % (parts_text, cut_text, grade)
    return {
        "ok": True, "parts": len(sizes), "part_sizes": sizes[:50],
        "min_part": min(sizes) if sizes else 0, "max_part": max(sizes) if sizes else 0,
        "avg_part": _r(_div(sum(sizes), len(sizes), 0.0)) if sizes else 0.0,
        "imbalance": _r(imbalance) if imbalance is not None else None,
        "load_balance_score": _r(load_score, 2) if load_score is not None else None,
        "cut_edges": int(cuts) if have_cut else None,
        "total_edges": int(totals) if totals > 0 else None,
        "cut_ratio": _r(cut_ratio, 6) if cut_ratio is not None else None,
        "grade": grade,
        "rule": "imbalance = (max-avg)/avg; excellent if <=3% imbalance and <=15% cut",
        "verdict": verdict,
    }


# =========================================================================== #
# cfd
# =========================================================================== #
def mesh_quality(aspect_ratios: Any = None, skewness: Any = None) -> Dict[str, Any]:
    """Aspect-ratio and skewness statistics with the repair verdict."""
    ars = [v for v in _nums(aspect_ratios) if v > 0]
    skews = [v for v in _nums(skewness) if v >= 0]
    if not ars and not skews:
        return _missing("aspect_ratios or skewness",
                        {"aspect_ratios": [1.2, 3.4, 25.0], "skewness": [0.2, 0.55, 0.93]})
    out: Dict[str, Any] = {"ok": True}
    if ars:
        ordered = sorted(ars)
        p95 = ordered[min(len(ordered) - 1, int(0.95 * (len(ordered) - 1) + 0.5))]
        out.update({
            "cells": len(ars), "aspect_mean": _r(_div(sum(ars), len(ars), 0.0)),
            "aspect_max": _r(max(ars)), "aspect_p95": _r(p95),
            "above_5": sum(1 for v in ars if v > 5.0),
            "above_20": sum(1 for v in ars if v > 20.0),
        })
    if skews:
        out.update({
            "skew_cells": len(skews), "skew_mean": _r(_div(sum(skews), len(skews), 0.0)),
            "skew_max": _r(max(skews)),
            "skew_above_085": sum(1 for v in skews if v > 0.85),
        })
    ar_max = max(ars) if ars else 1.0
    sk_max = max(skews) if skews else 0.0
    if ar_max > 20.0 or sk_max > 0.95:
        verdict = "mesh requires repair (aspect ratio %.1f, skewness %.2f)" % (ar_max, sk_max)
        state = "requires repair"
    elif ar_max > 5.0 or sk_max > 0.80:
        verdict = "mesh marginal — repair recommended (aspect ratio %.1f, skewness %.2f)" % (
            ar_max, sk_max)
        state = "marginal"
    else:
        verdict = "mesh acceptable (max aspect ratio %.1f, max skewness %.2f)" % (
            ar_max, sk_max)
        state = "acceptable"
    out.update({"state": state,
                "rule": "repair if max AR > 20 or skew > 0.95; marginal above AR 5 / skew 0.8",
                "verdict": verdict})
    return out


def cfd_budget(cells: Any = 1000000, dof: Any = 1, steps: Any = 1000,
               ranks: Any = 1) -> Dict[str, Any]:
    """FLOP, memory and wall-clock budget for a cell x dof x step CFD run."""
    cell_count = rb.int_in(cells, 1, 1_000_000_000, 1_000_000)
    dof_count = rb.int_in(dof, 1, 1000, 1)
    step_count = rb.int_in(steps, 1, 100_000_000, 1000)
    rank_count = rb.int_in(ranks, 1, 1_000_000, 1)
    flops = float(cell_count) * dof_count * step_count * 200.0
    per_rank = _div(cell_count, rank_count, 0.0)
    memory_bytes = float(cell_count) * dof_count * 1024.0
    wall_s = _div(flops, 2.0e9 * rank_count, 0.0)
    per_step_s = _div(wall_s, step_count, 0.0)
    verdict = ("%.3g GFLOP over %d cells x %d dof x %d steps -> %.1f s on %d rank(s) "
               "(%.3f core-hours)" % (flops / 1e9, cell_count, dof_count, step_count,
                                      wall_s, rank_count, wall_s * rank_count / 3600.0))
    return {
        "ok": True, "cells": cell_count, "dof": dof_count, "steps": step_count,
        "ranks": rank_count, "flops": _r(flops, 2), "gflops": _r(flops / 1e9, 4),
        "per_rank_cells": _r(per_rank, 2),
        "memory_bytes": int(memory_bytes), "memory_mb": _r(memory_bytes / 1_048_576.0),
        "memory_per_rank_mb": _r(memory_bytes / rank_count / 1_048_576.0),
        "wall_s": _r(wall_s, 2), "wall_hours": _r(wall_s / 3600.0),
        "per_step_ms": _r(per_step_s * 1000.0, 4),
        "rule": "200 FLOP per cell-dof-step at 2 GFLOP/s per core, 1 KB per cell-dof",
        "verdict": verdict,
    }


def stability_check(cfl: Any = 0.5, vel: Any = 1.0, dx: Any = 0.01, dt: Any = 0.001,
                    nu: Any = 1e-5) -> Dict[str, Any]:
    """Courant number, diffusion number and the stable time-step limit."""
    target_cfl = rb.clamp(cfl, 0.0, 10.0, 0.5)
    velocity = rb.clamp(vel, 0.0, 1_000_000.0, 1.0)
    spacing = rb.clamp(dx, 1e-9, 1_000_000.0, 0.01)
    step = rb.clamp(dt, 0.0, 1_000_000.0, 0.001)
    viscosity = rb.clamp(nu, 0.0, 1.0, 1e-5)
    courant = _div(velocity * step, spacing, 0.0)
    diffusion = _div(viscosity * step, spacing * spacing, 0.0)
    adv_limit = _div(target_cfl * spacing, velocity, 0.0) if velocity > _EPS else 1e6
    diff_limit = _div(spacing * spacing, 2.0 * viscosity, 0.0) if viscosity > _EPS else 1e6
    dt_limit = min(adv_limit, diff_limit, 1e6)
    limiting = "convection (Courant)" if adv_limit <= diff_limit else "diffusion (von Neumann)"
    if courant <= 1.0 and diffusion <= 0.5:
        state = "stable"
    elif courant <= 1.1 and diffusion <= 0.6:
        state = "marginal"
    else:
        state = "unstable"
    verdict = ("Courant %.3f, diffusion %.3f -> %s; stable dt <= %.6g s, limited by %s"
               % (courant, diffusion, state, dt_limit, limiting))
    return {
        "ok": True, "cfl_target": _r(target_cfl), "vel": _r(velocity), "dx": _r(spacing, 6),
        "dt": _r(step, 6), "nu": _r(viscosity, 8),
        "courant": _r(courant, 6), "diffusion_number": _r(diffusion, 6),
        "adv_limit_s": _r(adv_limit, 6), "diff_limit_s": _r(diff_limit, 6),
        "stable_dt_s": _r(dt_limit, 6), "limiting_factor": limiting,
        "state": state, "rule": "Co = u dt/dx <= 1 and nu dt/dx^2 <= 0.5",
        "verdict": verdict,
    }


def bc_check(bcs: Any = None) -> Dict[str, Any]:
    """Audit a boundary-condition list: counts, numeric flow balance, gaps."""
    items = [rb.clean(b, 120) for b in _as_list(bcs) if rb.clean(b, 120)]
    if not items:
        return _missing("bcs", {"bcs": ["inlet:1.2", "outlet:pressure", "wall:no-slip",
                                        "symmetry:y"]})
    counts = {"inlet": 0, "outlet": 0, "wall": 0, "symmetry": 0, "periodic": 0,
              "other": 0}
    inlet_flow = 0.0
    outlet_flow = 0.0
    numeric = 0
    parsed: List[Dict[str, Any]] = []
    for item in items:
        kind, _, spec = item.partition(":")
        kind = kind.strip().lower()
        spec = spec.strip()
        if kind in ("inlet", "inflow", "velocity-inlet", "mass-flow-inlet"):
            counts["inlet"] += 1
            num = _num(spec, float("nan"))
            if not math.isnan(num):
                inlet_flow += num
                numeric += 1
            parsed.append({"raw": item, "kind": "inlet", "spec": spec})
        elif kind in ("outlet", "outflow", "pressure-outlet", "exit"):
            counts["outlet"] += 1
            num = _num(spec, float("nan"))
            if not math.isnan(num):
                outlet_flow += num
                numeric += 1
            parsed.append({"raw": item, "kind": "outlet", "spec": spec})
        elif kind in ("wall", "no-slip", "slip-wall"):
            counts["wall"] += 1
            parsed.append({"raw": item, "kind": "wall", "spec": spec})
        elif kind in ("symmetry", "sym", "symmetryplane"):
            counts["symmetry"] += 1
            parsed.append({"raw": item, "kind": "symmetry", "spec": spec})
        elif kind in ("periodic", "cyclic"):
            counts["periodic"] += 1
            parsed.append({"raw": item, "kind": "periodic", "spec": spec})
        else:
            counts["other"] += 1
            parsed.append({"raw": item, "kind": "other", "spec": spec})
    problems: List[str] = []
    if not counts["inlet"]:
        problems.append("no inlet boundary")
    if not counts["outlet"]:
        problems.append("no outlet boundary")
    if not counts["wall"]:
        problems.append("no wall boundary")
    if counts["inlet"] == 0 and counts["outlet"] == 0:
        problems.append("closed domain: no inflow or outflow")
    net_flow = inlet_flow - outlet_flow
    balance: Optional[float] = None
    if numeric >= 2 and abs(inlet_flow) > _EPS:
        balance = _div(net_flow, inlet_flow, 0.0)
        if abs(balance) > 0.05:
            problems.append("net flow imbalance %.1f%%" % (balance * 100.0))
    balanced = (balance is not None and abs(balance) <= 0.05)
    verdict = ("%d BC(s): %d inlet / %d outlet / %d wall / %d symmetry; %s"
               % (len(items), counts["inlet"], counts["outlet"], counts["wall"],
                  counts["symmetry"],
                  "consistent" if not problems else "; ".join(problems)))
    return {
        "ok": True, "count": len(items), "counts": counts, "boundaries": parsed[:40],
        "inlet_flow": _r(inlet_flow), "outlet_flow": _r(outlet_flow),
        "net_flow": _r(net_flow), "balance_ratio": _r(balance) if balance is not None else None,
        "balanced": balanced, "numeric_bcs": numeric, "problems": problems,
        "rule": "mass in must equal mass out within 5%; inlet, outlet and wall required",
        "verdict": verdict,
    }


# =========================================================================== #
# coastal-hydro
# =========================================================================== #
def grid_plan(domain_km: Any = 50.0, res_m: Any = 100.0, ranks: Any = 1) -> Dict[str, Any]:
    """Cell count, per-rank split, memory and the gravity-wave time step."""
    span_km = rb.clamp(domain_km, 0.001, 100_000.0, 50.0)
    spacing = rb.clamp(res_m, 0.1, 1_000_000.0, 100.0)
    rank_count = rb.int_in(ranks, 1, 1_000_000, 1)
    side = _div(span_km * 1000.0, spacing, 0.0)
    cells = side * side
    per_rank = _div(cells, rank_count, 0.0)
    memory_bytes = cells * 200.0
    depth = 10.0
    celerity = math.sqrt(_G * depth)
    cfl_target = 0.5
    timestep = _div(cfl_target * spacing, celerity, 0.0)
    steps_per_hour = _div(3600.0, timestep, 0.0)
    verdict = ("%d x %d = %.3g cells (%.3g per rank); dt ~ %.3f s from sqrt(g*h)=%.2f m/s"
               % (int(side), int(side), cells, per_rank, timestep, celerity))
    return {
        "ok": True, "domain_km": _r(span_km), "res_m": _r(spacing), "ranks": rank_count,
        "cells_per_side": _r(side, 2), "cells": _r(cells, 2),
        "cells_per_rank": _r(per_rank, 2),
        "memory_bytes": int(memory_bytes), "memory_mb": _r(memory_bytes / 1_048_576.0),
        "wave_speed_ms": _r(celerity), "timestep_s": _r(timestep, 4),
        "steps_per_hour": _r(steps_per_hour, 2),
        "rule": "cells = (domain_km*1000/res_m)^2; dt = 0.5*dx/sqrt(g*10 m)",
        "verdict": verdict,
    }


def forcing_check(tide_amp: Any = 1.0, storm_surge: Any = 0.5,
                  wind_ms: Any = 15.0) -> Dict[str, Any]:
    """Still-water elevation, wind setup and the combined water level."""
    tide = rb.clamp(tide_amp, 0.0, 30.0, 1.0)
    surge = rb.clamp(storm_surge, -10.0, 30.0, 0.5)
    wind = rb.clamp(wind_ms, 0.0, 120.0, 15.0)
    swl = tide + surge
    setup = 0.0015 * wind * wind
    combined = swl + setup
    if combined < 0.5:
        category = "calm"
    elif combined < 1.5:
        category = "moderate"
    elif combined < 3.0:
        category = "storm"
    else:
        category = "extreme"
    if wind < 5:
        beaufort = "light air"
    elif wind < 11:
        beaufort = "light breeze"
    elif wind < 20:
        beaufort = "moderate breeze"
    elif wind < 32:
        beaufort = "strong gale"
    else:
        beaufort = "storm force"
    verdict = ("tide %.2f + surge %.2f + setup %.3f = %.2f m -> %s (%s)"
               % (tide, surge, setup, combined, category, beaufort))
    return {
        "ok": True, "tide_amp": _r(tide), "storm_surge": _r(surge),
        "wind_ms": _r(wind), "still_water_level": _r(swl),
        "wave_setup": _r(setup), "combined_level": _r(combined),
        "category": category, "wind_category": beaufort,
        "headroom_to_extreme_m": _r(max(0.0, 3.0 - combined)),
        "rule": "total = tide + surge + 0.0015*wind^2 (m); calm<0.5<moderate<1.5<storm<3<extreme",
        "verdict": verdict,
    }


def flood_scenario(depths: Any = None,
                   thresholds: Any = (0.1, 0.5, 1.0)) -> Dict[str, Any]:
    """Inundation statistics: max/mean depth and the share above each threshold."""
    values = [v for v in _nums(depths)]
    if not values:
        return _missing("depths", {"depths": [0.05, 0.4, 1.2, 0.0, 2.5],
                                   "thresholds": [0.1, 0.5, 1.0]})
    levels = sorted({t for t in _nums(thresholds) if t > 0}) or [0.1, 0.5, 1.0]
    count = len(values)
    maximum = max(values)
    mean = _div(sum(values), count, 0.0)
    above = [{"threshold_m": _r(level),
              "count": sum(1 for v in values if v > level),
              "fraction": _r(_div(sum(1 for v in values if v > level), count, 0.0))}
             for level in levels]
    exposed = sum(1 for v in values if v > min(levels))
    exposed_share = _div(exposed, count, 0.0)
    dry_share = 1.0 - exposed_share
    verdict = ("%d sample(s): max %.2f m, mean %.2f m; %.1f%% exposed above %.2f m"
               % (count, maximum, mean, exposed_share * 100.0, min(levels)))
    return {
        "ok": True, "samples": count, "max_depth": _r(maximum), "mean_depth": _r(mean),
        "min_depth": _r(min(values)), "exposed": exposed,
        "exposed_share": _r(exposed_share), "dry_share": _r(dry_share),
        "above": above, "thresholds": [_r(t) for t in levels],
        "rule": "exposed = sample depth above the smallest threshold",
        "verdict": verdict,
    }


def sediment_budget(sources: Any = None, sinks: Any = None) -> Dict[str, Any]:
    """Sediment source/sink totals and the closure error."""
    src = [v for v in _nums(sources)]
    snk = [v for v in _nums(sinks)]
    if not src:
        return _missing("sources", {"sources": [120.0, 45.0, 30.0],
                                    "sinks": [140.0, 50.0]})
    source_total = sum(src)
    sink_total = sum(snk)
    closure_pct = _div(source_total - sink_total, source_total, 0.0) * 100.0 if source_total > _EPS else 0.0
    if abs(closure_pct) <= 5.0:
        state = "closed"
    elif closure_pct > 0:
        state = "surplus"
    else:
        state = "deficit"
    verdict = ("sources %.1f vs sinks %.1f -> %+.1f%% closure (%s)"
               % (source_total, sink_total, closure_pct, state))
    return {
        "ok": True, "n_sources": len(src), "n_sinks": len(snk),
        "source_total": _r(source_total), "sink_total": _r(sink_total),
        "net": _r(source_total - sink_total), "closure_pct": _r(closure_pct),
        "state": state,
        "rule": "closure error = (sources - sinks)/sources; closed within +/-5%",
        "verdict": verdict,
    }


# =========================================================================== #
# astronomy
# =========================================================================== #
def obs_plan(ra: Any = 0.0, dec: Any = 0.0, lat: Any = 0.0, lst: Any = 0.0,
             exposure: Any = 300) -> Dict[str, Any]:
    """Hour angle, altitude, airmass and visibility of one target (all degrees)."""
    ra_deg = rb.clamp(ra, -360.0, 360.0, 0.0) % 360.0
    dec_deg = rb.clamp(dec, -90.0, 90.0, 0.0)
    lat_deg = rb.clamp(lat, -90.0, 90.0, 0.0)
    lst_deg = rb.clamp(lst, -360.0, 720.0, 0.0) % 360.0
    exposure_s = rb.clamp(exposure, 1.0, 86_400.0, 300.0)
    ha_deg = ((lst_deg - ra_deg + 180.0) % 360.0) - 180.0
    ha = math.radians(ha_deg)
    dec_r = math.radians(dec_deg)
    lat_r = math.radians(lat_deg)
    sin_alt = (math.sin(dec_r) * math.sin(lat_r)
               + math.cos(dec_r) * math.cos(lat_r) * math.cos(ha))
    sin_alt = max(-1.0, min(1.0, sin_alt))
    alt_deg = math.degrees(math.asin(sin_alt))
    zenith = 90.0 - alt_deg
    airmass: Optional[float] = None
    if zenith < 90.0:
        denom = math.cos(math.radians(zenith)) + 0.50572 * (96.07995 - zenith) ** -1.6364
        airmass = _r(_div(1.0, denom, 0.0), 4) if denom > _EPS else None
    visible = alt_deg >= 15.0
    if not visible:
        reason = "target is below the 15 deg airmass limit"
    elif airmass is not None and airmass > 2.0:
        reason = "visible but low (airmass %.2f)" % airmass
    else:
        reason = "well placed for observing"
    verdict = ("altitude %.1f deg, HA %.1f deg, airmass %s -> %s"
               % (alt_deg, ha_deg,
                  "%.3f" % airmass if airmass is not None else "n/a", reason))
    return {
        "ok": True, "ra": _r(ra_deg), "dec": _r(dec_deg), "lat": _r(lat_deg),
        "lst": _r(lst_deg), "hour_angle_deg": _r(ha_deg, 4),
        "alt_deg": _r(alt_deg, 4), "zenith_deg": _r(zenith, 4),
        "airmass": airmass, "visible": visible, "exposure_s": int(exposure_s),
        "exposure_min": _r(exposure_s / 60.0, 2),
        "rule": "HA = lst - ra wrapped to [-180,180]; alt from spherical trig; visible when alt >= 15",
        "verdict": verdict,
    }


def fov_plan(pixel_scale: Any = 1.0, pixels: Any = 2048) -> Dict[str, Any]:
    """Field of view in arcsec / arcmin / degrees for a detector."""
    scale = rb.clamp(pixel_scale, 0.001, 600.0, 1.0)
    side = rb.int_in(pixels, 1, 100_000, 2048)
    arcsec = scale * side
    arcmin = arcsec / 60.0
    degrees = arcsec / 3600.0
    megapixel = side * side / 1e6
    if degrees >= 1.0:
        kind = "wide-field"
    elif arcmin <= 10.0:
        kind = "high-resolution"
    else:
        kind = "medium-field"
    verdict = ("%.1f arcsec/pixel x %d px = %.1f arcmin (%.3f deg) -> %s"
               % (scale, side, arcmin, degrees, kind))
    return {
        "ok": True, "pixel_scale": _r(scale), "pixels": side,
        "field_arcsec": _r(arcsec, 2), "field_arcmin": _r(arcmin, 4),
        "field_deg": _r(degrees, 4), "megapixels": _r(megapixel, 3),
        "class": kind,
        "rule": "FOV = pixel_scale x pixels; wide-field >= 1 deg, high-resolution <= 10 arcmin",
        "verdict": verdict,
    }


def photometry_plan(mag: Any = 18.0, zeropoint: Any = 25.0, sky_mag: Any = 21.0,
                    aperture: Any = 8) -> Dict[str, Any]:
    """Source flux, sky background, noise and SNR for one aperture measurement."""
    target_mag = rb.clamp(mag, -50.0, 60.0, 18.0)
    zp = rb.clamp(zeropoint, 0.0, 60.0, 25.0)
    sky = rb.clamp(sky_mag, 0.0, 60.0, 21.0)
    diameter = rb.clamp(aperture, 1.0, 200.0, 8.0)
    read_noise = 5.0
    source = 10.0 ** (-0.4 * (target_mag - zp))
    sky_per_pixel = 10.0 ** (-0.4 * (sky - zp))
    npix = math.pi * (diameter / 2.0) ** 2
    noise = math.sqrt(max(0.0, source + npix * (sky_per_pixel + read_noise ** 2)
                          + npix * sky_per_pixel))
    snr = _div(source, noise, 0.0)
    if snr >= 100.0:
        quality = "excellent"
    elif snr >= 20.0:
        quality = "good"
    elif snr >= 5.0:
        quality = "marginal"
    else:
        quality = "too noisy"
    verdict = ("source %.1f e-, sky %.3f e-/px over %.0f px -> SNR %.1f (%s)"
               % (source, sky_per_pixel, npix, snr, quality))
    return {
        "ok": True, "mag": _r(target_mag), "zeropoint": _r(zp), "sky_mag": _r(sky),
        "aperture_px": _r(diameter), "npix": _r(npix, 2),
        "flux_ratio": _r(source), "sky_per_pixel": _r(sky_per_pixel, 4),
        "read_noise": read_noise, "noise": _r(noise, 4), "snr": _r(snr, 2),
        "quality": quality,
        "rule": "flux = 10^(-0.4(mag-ZP)); noise = sqrt(src + npix(sky+rn^2) + npix*sky)",
        "verdict": verdict,
    }


def spectra_plan(wave_start: Any = 400.0, wave_end: Any = 700.0,
                 resolution: Any = 2000) -> Dict[str, Any]:
    """Spectral span, resolution element, channel count and Nyquist sampling."""
    start = rb.clamp(wave_start, 1.0, 1e7, 400.0)
    end = rb.clamp(wave_end, 1.0, 1e7, 700.0)
    if end < start:
        start, end = end, start
    r_value = rb.clamp(resolution, 1.0, 1e7, 2000.0)
    span = end - start
    mid = (start + end) / 2.0
    delta = _div(mid, r_value, 0.0)
    channels = _div(span, delta, 0.0)
    nyquist_channels = channels * 2.0
    # one channel per resolution element is critically sampled; Nyquist wants two
    samples_per_element = 1.0
    sampling_ok = samples_per_element >= 2.0
    verdict = ("%.0f-%.0f A, R=%d -> dlambda %.4f A over %d channels; %s"
               % (start, end, int(r_value), delta, int(channels),
                  "Nyquist-sampled" if sampling_ok else
                  "critically sampled: bin 2x (%d channels) for Nyquist"
                  % int(nyquist_channels)))
    return {
        "ok": True, "wave_start": _r(start), "wave_end": _r(end),
        "wave_mid": _r(mid), "span": _r(span), "resolution": _r(r_value),
        "delta_lambda": _r(delta, 6), "channels": int(channels),
        "nyquist_channels": int(nyquist_channels),
        "samples_per_element": samples_per_element, "sampling_ok": sampling_ok,
        "rule": "dlambda = lambda_mid / R; Nyquist needs 2 samples per resolution element",
        "verdict": verdict,
    }


# =========================================================================== #
# gnss
# =========================================================================== #
def signal_plan(cn0: Any = 45.0, integration_ms: Any = 1.0,
                bandwidth: Any = 2e6) -> Dict[str, Any]:
    """Post-integration SNR estimate and the detection margin in dB."""
    carrier = rb.clamp(cn0, 0.0, 80.0, 45.0)
    integration = rb.clamp(integration_ms, 1e-4, 1e7, 1.0)
    band = rb.clamp(bandwidth, 1.0, 1e10, 2e6)
    seconds = integration / 1000.0
    snr_db = carrier + 10.0 * math.log10(max(seconds, 1e-12))
    margin = snr_db - 14.0
    detected = margin >= 0.0
    verdict = ("C/N0 %.1f dB-Hz over %.3f ms at %.3g Hz -> SNR %.1f dB, margin %+.1f dB (%s)"
               % (carrier, integration, band, snr_db, margin,
                  "detectable" if detected else "below the 14 dB threshold"))
    return {
        "ok": True, "cn0": _r(carrier), "integration_ms": _r(integration, 6),
        "bandwidth_hz": _r(band, 2), "integration_s": _r(seconds, 8),
        "snr_db": _r(snr_db, 4), "threshold_db": 14.0, "margin_db": _r(margin, 4),
        "detected": detected,
        "rule": "SNR_dB = C/N0 + 10log10(T) - 10log10(B); detect at >= 14 dB",
        "verdict": verdict,
    }


def position_budget(n_sats: Any = 8, dops: Any = None) -> Dict[str, Any]:
    """UERE x DOP accuracy split into horizontal / vertical classes."""
    sats = rb.int_in(n_sats, 0, 1000, 8)
    uere = 3.0
    spec = dops if isinstance(dops, dict) else {}
    hdop = rb.clamp(spec.get("hdop", 1.2), 0.5, 99.0, 1.2)
    vdop = rb.clamp(spec.get("vdop", 1.8), 0.5, 99.0, 1.8)
    horizontal = uere * hdop
    vertical = uere * vdop
    horizontal_3d = uere * math.sqrt(hdop * hdop + vdop * vdop)
    geometry = "strong" if hdop <= 1.5 and vdop <= 2.5 else "weak"
    if horizontal < 0.1:
        klass = "cm-class"
    elif horizontal < 1.0:
        klass = "dm-class"
    elif horizontal < 15.0:
        klass = "m-class"
    else:
        klass = "10m-class"
    note = "" if sats >= 4 else " (fewer than 4 satellites: no fix)"
    verdict = ("UERE %.1f m, HDOP %.2f / VDOP %.2f -> %.1f m horizontal, %.1f m vertical: %s%s"
               % (uere, hdop, vdop, horizontal, vertical, klass, note))
    return {
        "ok": True, "n_sats": sats, "uere_m": uere, "hdop": _r(hdop),
        "vdop": _r(vdop), "horizontal_m": _r(horizontal, 2),
        "vertical_m": _r(vertical, 2), "radius_3d_m": _r(horizontal_3d, 2),
        "accuracy_class": klass, "geometry": geometry,
        "fix_possible": sats >= 4,
        "rule": "accuracy = UERE x DOP; cm<0.1 m, dm<1 m, m<15 m else 10 m class",
        "verdict": verdict,
    }


def acq_plan(search_bins: Any = 20000, dwell: Any = 0.001) -> Dict[str, Any]:
    """Acquisition time for one satellite and for the whole sky plane."""
    bins = rb.int_in(search_bins, 1, 1_000_000_000, 20_000)
    dwell_s = rb.clamp(dwell, 1e-6, 10.0, 0.001)
    channels = 12
    satellites = 32
    per_sat_s = bins * dwell_s
    serial_s = per_sat_s * satellites
    parallel_s = _div(serial_s, channels, 0.0)
    verdict = ("%d bins x %.4g s = %.1f s per satellite; %d sats over %d channels = %.1f s"
               % (bins, dwell_s, per_sat_s, satellites, channels, parallel_s))
    return {
        "ok": True, "search_bins": bins, "dwell_s": _r(dwell_s, 8),
        "channels": channels, "satellites": satellites,
        "per_satellite_s": _r(per_sat_s, 4), "serial_all_s": _r(serial_s, 2),
        "parallel_all_s": _r(parallel_s, 2),
        "parallel_gain": _r(_div(serial_s, max(parallel_s, _EPS), 1.0), 2),
        "rule": "time = bins x dwell; 32 satellites multiplexed over 12 parallel channels",
        "verdict": verdict,
    }


# =========================================================================== #
# physics-engine
# =========================================================================== #
def sim_plan(fps: Any = 60.0, steps: Any = 1000, bodies: Any = 100) -> Dict[str, Any]:
    """Per-frame cost, wall time and whether the frame budget is met."""
    target_fps = rb.clamp(fps, 0.1, 10_000.0, 60.0)
    step_count = rb.int_in(steps, 1, 100_000_000, 1000)
    body_count = rb.int_in(bodies, 1, 1_000_000, 100)
    ms_per_frame = 0.02 * (float(body_count) ** 1.15)
    budget_ms = _div(1000.0, target_fps, 0.0)
    total_s = _div(ms_per_frame * step_count, 1000.0, 0.0)
    feasible = ms_per_frame <= budget_ms
    load = _div(ms_per_frame, budget_ms, 0.0)
    verdict = ("%d bodies -> %.2f ms/frame vs %.2f ms budget: %s (%.2f s for %d steps)"
               % (body_count, ms_per_frame, budget_ms,
                  "real-time feasible" if feasible else "over budget",
                  total_s, step_count))
    return {
        "ok": True, "fps": _r(target_fps, 2), "steps": step_count, "bodies": body_count,
        "ms_per_frame": _r(ms_per_frame, 4), "budget_ms": _r(budget_ms, 4),
        "budget_use": _r(load), "real_time_feasible": feasible,
        "total_s": _r(total_s, 3), "total_minutes": _r(total_s / 60.0, 3),
        "rule": "ms/frame ~= 0.02 * bodies^1.15; feasible when under 1000/fps",
        "verdict": verdict,
    }


def timestep_check(stiffness: Any = 1000.0, mass: Any = 1.0,
                   dt: Any = 0.016) -> Dict[str, Any]:
    """Spring frequency, explicit stable step and the safety ratio."""
    k = rb.clamp(stiffness, 0.0, 1e12, 1000.0)
    m = rb.clamp(mass, 1e-9, 1e12, 1.0)
    step = rb.clamp(dt, 0.0, 1e6, 0.016)
    omega = math.sqrt(_div(k, m, 0.0))
    if omega <= _EPS:
        stable_dt = 1e6
        ratio = 0.0
    else:
        stable_dt = 0.2 * 2.0 / omega
        ratio = _div(step, stable_dt, 0.0)
    if ratio <= 1.0:
        state = "stable"
    elif ratio <= 1.5:
        state = "marginal"
    else:
        state = "unstable"
    verdict = ("omega %.2f rad/s -> stable dt %.5f s; using %.4f s (ratio %.2f): %s"
               % (omega, stable_dt, step, ratio, state))
    return {
        "ok": True, "stiffness": _r(k), "mass": _r(m), "dt": _r(step, 6),
        "omega": _r(omega, 4), "stable_dt_s": _r(stable_dt, 6),
        "ratio": _r(ratio, 4), "state": state,
        "substeps_needed": int(math.ceil(ratio)) if ratio > 1.0 else 1,
        "rule": "omega = sqrt(k/m); explicit stable dt = 0.2 * 2/omega; ratio = dt/stable",
        "verdict": verdict,
    }


def contact_budget(bodies: Any = 100, pairs: Any = None,
                   iters: Any = 10) -> Dict[str, Any]:
    """Broad-phase pair count, narrow-phase tests and the per-frame cost."""
    body_count = rb.int_in(bodies, 1, 1_000_000, 100)
    iteration_count = rb.int_in(iters, 1, 1000, 10)
    if pairs is None:
        pair_count = body_count * (body_count - 1) // 2
    else:
        pair_count = rb.int_in(pairs, 0, 1_000_000_000, 0)
    us_per_test = 2.0
    cost_us = pair_count * iteration_count * us_per_test
    cost_ms = cost_us / 1000.0
    budget_ms = 1000.0 / 60.0
    feasible = cost_ms <= budget_ms
    naive_pairs = body_count * (body_count - 1) // 2
    savings = 1.0 - _div(pair_count, max(naive_pairs, 1), 1.0)
    verdict = ("%d bodies / %d pairs x %d iters = %.2f ms/frame: %s"
               % (body_count, pair_count, iteration_count, cost_ms,
                  "fits 60 fps" if feasible else "over the 16.7 ms frame budget at 60 fps"))
    return {
        "ok": True, "bodies": body_count, "pairs": pair_count,
        "iterations": iteration_count, "us_per_test": us_per_test,
        "narrow_phase_tests": pair_count * iteration_count,
        "cost_us": _r(cost_us, 2), "cost_ms": _r(cost_ms, 3),
        "budget_ms": _r(budget_ms, 3), "fits_60fps": feasible,
        "broad_phase_savings": _r(max(0.0, min(1.0, savings)), 4),
        "rule": "cost = pairs x iterations x 2 us; compare with 16.7 ms per frame at 60 fps",
        "verdict": verdict,
    }


# =========================================================================== #
# cheminformatics
# =========================================================================== #
def mol_check(formula: Any = "C6H6", mass: Any = 78.11, logp: Any = 2.1,
              hbd: Any = 0.0, hba: Any = 0.0) -> Dict[str, Any]:
    """Lipinski rule-of-five audit for one molecule."""
    name = rb.clean(formula, 120)
    if not name.strip():
        return _missing("formula", {"formula": "C6H6", "mass": 78.11, "logp": 2.1,
                                    "hbd": 0.0, "hba": 0.0})
    weight = rb.clamp(mass, 0.0, 100_000.0, 78.11)
    log_p = rb.clamp(logp, -50.0, 50.0, 2.1)
    donors = rb.int_in(hbd, 0, 1000, 0)
    acceptors = rb.int_in(hba, 0, 1000, 0)
    checks = [
        ("mass", weight > 500.0, weight, "<= 500 Da"),
        ("logp", log_p > 5.0, log_p, "<= 5"),
        ("hbd", donors > 5, donors, "<= 5 donors"),
        ("hba", acceptors > 10, acceptors, "<= 10 acceptors"),
    ]
    violations = ["%s = %s (limit %s)" % (key, value, limit)
                  for key, failed, value, limit in checks if failed]
    passes = not violations
    verdict = ("%s: %d violation(s) -> %s"
               % (name, len(violations),
                  "drug-like (passes Ro5)" if passes
                  else "beyond Ro5: " + "; ".join(violations)))
    return {
        "ok": True, "formula": name, "mass": _r(weight), "logp": _r(log_p),
        "hbd": donors, "hba": acceptors,
        "violations": violations, "violation_count": len(violations),
        "passes_ro5": passes, "drug_like": passes,
        "rule": "Lipinski: mass<=500, logp<=5, hbd<=5, hba<=10",
        "verdict": verdict,
    }


_TOKEN = re.compile(r"Cl|Br|[CNOSPFI]|[cnosp]")


def smiles_stats(smiles: Any = "c1ccccc1") -> Dict[str, Any]:
    """Heavy-atom, ring, branch and bond counts plus the Hill formula (no H)."""
    text = rb.clean(smiles, 5000).strip()
    if not text:
        return _missing("smiles", {"smiles": "c1ccccc1"})
    atoms = [match.group(0) for match in _TOKEN.finditer(text)]
    heavy = len(atoms)
    canonical = {"C": "C", "N": "N", "O": "O", "S": "S", "P": "P", "F": "F", "I": "I",
                 "CL": "Cl", "BR": "Br"}
    histogram: Dict[str, int] = {}
    for symbol in atoms:
        key = canonical.get(symbol.upper(), symbol.upper())
        histogram[key] = histogram.get(key, 0) + 1
    if not histogram:
        return _missing("SMILES element tokens",
                        {"smiles": "CCO", "hint": "only C,N,O,S,P,F,Cl,Br,I are counted"})
    ring_marks = re.findall(r"%\d{2}|\d", text)
    rings = len(ring_marks) // 2
    branches = text.count("(")
    bonds = max(0, heavy - 1 + rings) if heavy else 0
    aromatic = any(symbol.islower() for symbol in atoms)
    order = (["C"] if "C" in histogram else []) + sorted(k for k in histogram if k != "C")
    formula = "".join(key + ("" if histogram[key] == 1 else str(histogram[key]))
                      for key in order)
    verdict = ("%s: %d heavy atoms, %d ring(s), %d branch(es), ~%d bonds%s"
               % (formula, heavy, rings, branches, bonds,
                  ", aromatic" if aromatic else ""))
    return {
        "ok": True, "smiles": text, "heavy_atoms": heavy, "rings": rings,
        "branches": branches, "bonds": bonds, "aromatic": aromatic,
        "elements": histogram, "formula": formula,
        "ring_closures": len(ring_marks),
        "rule": "bonds = atoms - 1 + rings; ring closure digits are counted in pairs",
        "verdict": verdict,
    }


def conformer_plan(rot_bonds: Any = 3, samples: Any = 50) -> Dict[str, Any]:
    """Conformer count from rotatable-bond sampling and the CPU-hour estimate."""
    rotatable = rb.int_in(rot_bonds, 0, 400, 3)
    sample_count = rb.int_in(samples, 1, 100_000, 50)
    per_torsion = 3
    if rotatable >= 11:
        combinations = 100_000
    else:
        combinations = min(per_torsion ** rotatable, 100_000)
    conformers = combinations * sample_count
    seconds = conformers * 0.5
    cpu_hours = seconds / 3600.0
    if conformers <= 5_000:
        state = "interactive"
    elif conformers <= 250_000:
        state = "batch job"
    else:
        state = "cluster job (capped by the 100000-combination rule)"
    verdict = ("%d rotatable bond(s) -> %d combinations x %d samples = %d conformers, "
               "%.2f CPU hours (%s)"
               % (rotatable, combinations, sample_count, conformers, cpu_hours, state))
    return {
        "ok": True, "rot_bonds": rotatable, "samples": sample_count,
        "combinations": combinations, "conformers": conformers,
        "cpu_seconds": _r(seconds, 2), "cpu_hours": _r(cpu_hours, 4),
        "state": state,
        "rule": "conformers = min(3^rot, 100000) x samples at 0.5 s each",
        "verdict": verdict,
    }


_DESCRIPTOR_CLASSES = ("topological", "geometric", "electronic", "fingerprint")
_DESCRIPTOR_SECONDS = {"topological": 0.001, "geometric": 0.25,
                       "electronic": 0.4, "fingerprint": 0.01}


def descriptor_plan(descriptors: Any = None) -> Dict[str, Any]:
    """Class breakdown and compute estimate for a descriptor list."""
    names = [rb.clean(d, 80) for d in _as_list(descriptors) if rb.clean(d, 80)]
    if not names:
        return _missing("descriptors",
                        {"descriptors": ["MolWt", "NumRotatableBonds", "TPSA",
                                         "LabuteASA", "HOMO", "MorganFP"]})
    counts = {name: 0 for name in _DESCRIPTOR_CLASSES}
    assigned: List[Dict[str, str]] = []
    for name in names:
        low = name.lower()
        if any(key in low for key in ("finger", "morgan", "maccs", "ecfp", "fp", "atom_pair")):
            klass = "fingerprint"
        elif any(key in low for key in ("geom", "3d", "shape", "volume", "asa", "surface",
                                        "pmi", "radius", "sphere")):
            klass = "geometric"
        elif any(key in low for key in ("charge", "homo", "lumo", "orbital", "electronic",
                                        "polar", "dipole", "electro")):
            klass = "electronic"
        else:
            klass = "topological"
        counts[klass] += 1
        if len(assigned) < 40:
            assigned.append({"name": name, "class": klass})
    seconds = sum(counts[k] * _DESCRIPTOR_SECONDS[k] for k in _DESCRIPTOR_CLASSES)
    heavy = counts["geometric"] + counts["electronic"]
    if seconds < 1.0:
        state = "instant (topological + fingerprints only)"
    elif seconds < 60.0:
        state = "seconds per molecule"
    else:
        state = "minutes per molecule: cache or subset"
    verdict = ("%d descriptor(s): %d topological, %d geometric, %d electronic, "
               "%d fingerprint -> %.3f s/molecule (%s)"
               % (len(names), counts["topological"], counts["geometric"],
                  counts["electronic"], counts["fingerprint"], seconds, state))
    return {
        "ok": True, "count": len(names), "descriptors": names[:40],
        "classes": counts, "assigned": assigned,
        "heavy_descriptors": heavy,
        "seconds_per_molecule": _r(seconds, 4),
        "seconds_per_1000": _r(seconds * 1000.0, 3),
        "state": state,
        "rule": "class by name heuristic; cost 0.001/0.01/0.25/0.4 s per descriptor",
        "verdict": verdict,
    }


__all__ = [
    "rank_map", "comm_plan", "scaling_model", "build_matrix",
    "solver_plan", "precond_plan", "sparsity_check", "fill_estimate",
    "partition_plan", "partition_quality",
    "mesh_quality", "cfd_budget", "stability_check", "bc_check",
    "grid_plan", "forcing_check", "flood_scenario", "sediment_budget",
    "obs_plan", "fov_plan", "photometry_plan", "spectra_plan",
    "signal_plan", "position_budget", "acq_plan",
    "sim_plan", "timestep_check", "contact_budget",
    "mol_check", "smiles_stats", "conformer_plan", "descriptor_plan",
]
