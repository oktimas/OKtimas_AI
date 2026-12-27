"""Waves 10-14 implementations for batch #161-#852 (#611-#852).

Behind these repos:

  async-runtime      boltons, pendulum, tqdm, watchfiles, anyio, trio, uvloop,
                     twisted
  sat-solving        CaDiCaL, Kissat
  carbon-sust.       cloud-carbon-footprint, codecarbon, scaphandre, SCI,
                     brightway2, olca-app
  compliance-audit   InSpec, ComplianceAsCode, OSCAL, trestle, ciso-assistant
  adversarial-ml     PyRIT, OWASP LLM Top 10, MITRE ATLAS, ART, CleverHans,
                     Foolbox, TextAttack, counterfit, modelscan, safetensors,
                     picklescan
  navigation-sim     JSBSim, FlightGear, OpenMDAO, OpenCPN, Signal K,
                     AIS-catcher, pyais, OpenSky API
  (+ the rest of the tail reuses the existing domain vocabulary)

House code, stdlib only, offline.  Nothing runs a model, attacks a system, flies
an aircraft or scans a file: every op is a plan, a calculation or an audit of
data the caller supplies.  The adversarial and scanning ops are defensive
planning tools — they never generate a live exploit.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                import json
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


def _round(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


# =========================================================================== #
# async-runtime (boltons / tqdm / anyio / trio / uvloop / twisted / watchfiles)
# =========================================================================== #
def concurrency_plan(tasks: int = 0, io_bound: int = 0, cpu_bound: int = 0,
                     workers: int = 0) -> Dict[str, Any]:
    """Choose the concurrency model from the real I/O vs CPU split."""
    total = max(0, _int(tasks, 0))
    io_n = max(0, _int(io_bound, 0))
    cpu_n = max(0, _int(cpu_bound, 0))
    if total <= 0:
        return _missing("tasks", {"tasks": 1000, "io_bound": 900,
                                  "cpu_bound": 100, "workers": 8})
    if io_n + cpu_n == 0:
        io_n = total
    pool = max(1, _int(workers, 0) or 8)
    io_share = io_n / float(max(1, io_n + cpu_n))
    if io_share > 0.7:
        model = "asyncio (trio/anyio) + uvloop"
        why = "mostly I/O: one loop with thousands of pending operations"
    elif io_share > 0.3:
        model = "asyncio for I/O + process pool for CPU"
        why = "mixed workload: keep the loop free and offload the CPU part"
    else:
        model = "process pool (cpu-bound)"
        why = "mostly CPU: a thread pool is limited by the GIL here"
    est_seconds_serial = total * 0.05
    est_seconds_parallel = est_seconds_serial * (1 - io_share) / pool + est_seconds_serial * io_share / max(pool, 32)
    return {
        "ok": True, "tasks": total, "io_bound": io_n, "cpu_bound": cpu_n,
        "io_share": _round(io_share, 2), "workers": pool,
        "model": model, "why": why,
        "serial_seconds_est": _round(est_seconds_serial, 1),
        "parallel_seconds_est": _round(est_seconds_parallel, 2),
        "speedup_est": _round(est_seconds_serial / max(0.01, est_seconds_parallel), 1),
        "rules": ["never block the event loop with CPU work",
                  "bound every queue with a maxsize",
                  "cancel outstanding tasks on the first fatal error"],
        "verdict": "concurrency plan ready",
    }


def progress_plan(items: int = 0, rate_per_sec: float = 0.0,
                  unit: str = "it") -> Dict[str, Any]:
    """Plan progress reporting: ETA, update frequency and overhead."""
    n = max(0, _int(items, 0))
    rate = max(0.0, _num(rate_per_sec, 0.0))
    if n <= 0:
        return _missing("items", {"items": 100000, "rate_per_sec": 500})
    if rate <= 0:
        rate = 100.0
    total_s = n / rate
    updates = min(n, max(1, int(total_s)))       # ~1 update per second
    u = rb.clean(unit or "it", 12)
    return {
        "ok": True, "items": n, "rate_per_sec": rate,
        "estimated_seconds": _round(total_s, 2),
        "update_every_items": max(1, n // updates),
        "updates": updates,
        "advice": ["update at most once per second; per-item updates dominate cost",
                   "always write progress to stderr, never stdout",
                   "disable the bar automatically when not a TTY"],
        "verdict": "~%.1fs for %d %s" % (total_s, n, u),
    }


def file_watch_plan(paths: Any = None, debounce_ms: int = 0,
               recursive: bool = True) -> Dict[str, Any]:
    """Plan a file-watcher: debounce, event budget and the classic pitfalls."""
    rows = [rb.clean(p, 200) for p in _as_list(paths) if rb.clean(p, 200)]
    if not rows:
        return _missing("paths", {"paths": ["src/", "tests/"], "debounce_ms": 250,
                                  "recursive": True})
    debounce = max(0, _int(debounce_ms, 0) or 250)
    events = len(rows) * (100 if recursive else 20)
    return {
        "ok": True, "paths": rows, "recursive": bool(recursive),
        "debounce_ms": debounce,
        "estimated_events_per_save": events,
        "rules": ["debounce writes: a save often fires 3+ events",
                  "ignore .git, node_modules and build output",
                  "watch the directory, not each file (renames break file watches)"],
        "verdict": "watcher plan ready",
    }


# =========================================================================== #
# sat-solving (CaDiCaL / Kissat)
# =========================================================================== #
def cnf_plan(variables: int = 0, clauses: int = 0, kind: str = "sat") -> Dict[str, Any]:
    """Plan a CNF instance and sanity-check its clause/variable ratio."""
    v = max(0, _int(variables, 0))
    c = max(0, _int(clauses, 0))
    if v <= 0 or c <= 0:
        return _missing("variables and clauses",
                        {"variables": 100000, "clauses": 450000, "kind": "sat"})
    ratio = c / float(v)
    # the random 3-SAT phase transition lives near 4.26
    verdict = ("under-constrained: almost always satisfiable" if ratio < 3.5
               else "near the phase transition: hardest instances" if ratio <= 5.0
               else "over-constrained: often unsatisfiable")
    kind_s = rb.clean(kind or "sat", 10).lower()
    return {
        "ok": True, "variables": v, "clauses": c, "ratio": _round(ratio, 2),
        "kind": kind_s, "regime": verdict,
        "advice": ["use DIMACS CNF and 1-based variable indices",
                   "a proof of UNSAT needs a proof format (DRAT), not just an exit code",
                   "shrink with preprocessing before measuring solver speed"],
        "verdict": verdict,
    }


def sat_budget(variables: int = 0, clauses: int = 0, ratio: float = 0.0) -> Dict[str, Any]:
    """Estimate a SAT run budget from instance size (rough, honest bounds)."""
    v = max(0, _int(variables, 0))
    c = max(0, _int(clauses, 0))
    if v <= 0:
        return _missing("variables", {"variables": 50000, "clauses": 200000})
    r = _num(ratio, 0.0) or (c / float(v) if c else 4.26)
    # exponential in the transition region, near-linear outside it
    if 3.5 <= r <= 5.0:
        est_seconds = 2 ** min(30, v ** 0.33) / 1000.0
        note = "phase-transition instances are the hard ones"
    else:
        est_seconds = max(0.01, v ** 1.2 / 2e6)
        note = "outside the transition region propagation dominates"
    return {
        "ok": True, "variables": v, "clauses": c, "ratio": _round(r, 2),
        "estimated_seconds": _round(est_seconds, 3),
        "note": note,
        "advice": ["set a hard timeout and report UNKNOWN, never a fake SAT/UNSAT",
                   "try both CaDiCaL and Kissat; they win on different families"],
        "verdict": "budget ~%.3fs" % est_seconds,
    }


def solver_pick(kind: str = "", size: int = 0,
                need_unsat_proof: bool = False) -> Dict[str, Any]:
    """Pick CaDiCaL vs Kissat (vs a SMT solver) for the job."""
    k = rb.clean(kind or "sat", 16).lower()
    n = max(0, _int(size, 0))
    if not k:
        return _missing("kind", {"kind": "sat", "size": 200000,
                                 "need_unsat_proof": True})
    if k in ("smt", "theory", "arithmetic"):
        choice, why = "cvc5/z3", "theory reasoning is required, not plain CNF"
    elif need_unsat_proof:
        choice, why = "CaDiCaL", "emits DRAT proofs and won recent SAT competitions"
    elif n and n > 1000000:
        choice, why = "Kissat", "strong on large industrial instances"
    else:
        choice, why = "CaDiCaL", "solid default with preprocessing"
    return {
        "ok": True, "kind": k, "size": n,
        "need_unsat_proof": bool(need_unsat_proof),
        "recommended": choice, "why": why,
        "advice": ["run both with a shared timeout and take the winner",
                   "record the exact solver version with every result"],
        "verdict": "use %s" % choice,
    }


# =========================================================================== #
# carbon-sustainability (cloud-carbon-footprint / codecarbon / scaphandre / SCI)
# =========================================================================== #
_REGION_INTENSITY = {   # gCO2e per kWh (order of magnitude, documented ranges)
    "us": 380, "eu": 250, "uk": 230, "germany": 350, "france": 60,
    "sweden": 30, "norway": 25, "pakistan": 450, "india": 630, "china": 580,
    "world": 475, "aws-us-east-1": 380, "aws-eu-west-1": 300,
}


def carbon_estimate(kwh: float = 0.0, region: str = "world",
                    hours: float = 0.0) -> Dict[str, Any]:
    """Estimate operational carbon for an energy figure in a region."""
    energy = max(0.0, _num(kwh, 0.0))
    if energy <= 0:
        return _missing("kwh", {"kwh": 10.5, "region": "eu", "hours": 24})
    key = rb.clean(region or "world", 40).lower()
    intensity = _REGION_INTENSITY.get(key)
    if intensity is None:
        intensity = _REGION_INTENSITY["world"]
    grams = energy * intensity
    hours_n = max(0.0, _num(hours, 0.0))
    return {
        "ok": True, "kwh": energy, "region": key,
        "grid_intensity_g_per_kwh": intensity,
        "emissions_g_co2e": _round(grams, 1),
        "emissions_kg_co2e": _round(grams / 1000.0, 3),
        "equiv_km_driven": _round(grams / 170.0, 2),
        "hours": hours_n or None,
        "note": "operational emissions only; hardware embodied carbon is separate",
        "advice": ["shift batch jobs to a low-carbon region/hour",
                   "report the intensity source with the number"],
        "verdict": "%.1f gCO2e" % grams,
    }


def energy_budget(instances: int = 0, gpu_hours: float = 0.0,
                  pue: float = 1.2) -> Dict[str, Any]:
    """Estimate energy and carbon for a compute budget (PUE applied)."""
    n = max(0, _int(instances, 0))
    gpu_h = max(0.0, _num(gpu_hours, 0.0))
    overhead = max(1.0, _num(pue, 1.2))
    if n <= 0 and gpu_h <= 0:
        return _missing("instances or gpu_hours",
                        {"instances": 4, "gpu_hours": 100, "pue": 1.2})
    # rough per-unit draw: 0.25 kW per instance-hour, 0.4 kW per GPU-hour
    kwh = (n * 0.25 + gpu_h * 0.4) * overhead
    grams = kwh * _REGION_INTENSITY["world"]
    return {
        "ok": True, "instances": n, "gpu_hours": gpu_h, "pue": overhead,
        "kwh": _round(kwh, 2),
        "emissions_kg_co2e": _round(grams / 1000.0, 2),
        "warnings": (["PUE below 1.0 is physically impossible"] if _num(pue, 1.2) < 1.0
                     else ["PUE above 2.0 suggests an inefficient facility"]
                     if _num(pue, 1.2) > 2.0 else []),
        "advice": ["cut idle GPU time before buying efficiency",
                   "prefer the region with the lowest intensity for batch work"],
        "verdict": "~%.1f kWh, ~%.1f kg CO2e" % (kwh, grams / 1000.0),
    }


_LCA_CO2 = {"aluminium": 11.0, "steel": 1.9, "copper": 3.8, "silicon": 30.0,
            "plastic": 2.5, "glass": 1.2, "concrete": 0.15, "paper": 1.0}


def lca_plan(material: str = "", mass_kg: float = 0.0,
             process: str = "") -> Dict[str, Any]:
    """Plan a cradle-to-gate LCA estimate for a material mass."""
    mat = rb.clean(material or "", 30).lower()
    mass = max(0.0, _num(mass_kg, 0.0))
    if not mat or mass <= 0:
        return _missing("material and mass_kg",
                        {"material": "aluminium", "mass_kg": 2.0,
                         "process": "primary"})
    factor = _LCA_CO2.get(mat)
    if factor is None:
        return {"ok": False, "error": "unknown material %r" % mat,
                "known": sorted(_LCA_CO2)}
    proc = rb.clean(process or "primary", 30).lower()
    if proc in ("recycled", "secondary"):
        factor *= 0.15          # recycling is roughly an order of magnitude lower
    grams = mass * factor * 1000.0
    return {
        "ok": True, "material": mat, "mass_kg": mass, "process": proc,
        "factor_kg_co2e_per_kg": _round(factor, 3),
        "emissions_kg_co2e": _round(grams / 1000.0, 3),
        "scope": "cradle-to-gate (material production), not use or disposal",
        "advice": ["state the database and version behind every factor",
                   "recycled content changes the number by ~10x"],
        "verdict": "%.3f kg CO2e" % (grams / 1000.0),
    }


# =========================================================================== #
# compliance-audit (InSpec / ComplianceAsCode / OSCAL / trestle / CISO Assistant)
# =========================================================================== #
_FRAMEWORKS = {
    "soc2": {"controls": 64, "family": "trust services"},
    "iso27001": {"controls": 93, "family": "ISMS Annex A"},
    "nist80053": {"controls": 1000, "family": "federal control catalogue"},
    "pci-dss": {"controls": 250, "family": "payment card"},
    "hipaa": {"controls": 45, "family": "health information"},
    "gdpr": {"controls": 99, "family": "privacy articles"},
    "cis": {"controls": 150, "family": "technical hardening"},
}


def control_map(framework: str = "", controls: Any = None) -> Dict[str, Any]:
    """Map implemented controls to a framework and report the gaps."""
    fw = rb.clean(framework or "", 20).lower()
    if not fw:
        return _missing("framework", {"framework": "soc2",
                                      "controls": ["CC6.1", "CC7.2"]})
    spec = _FRAMEWORKS.get(fw)
    if spec is None:
        return {"ok": False, "error": "unknown framework %r" % fw,
                "known": sorted(_FRAMEWORKS)}
    implemented = [rb.clean(c, 40) for c in _as_list(controls) if rb.clean(c, 40)]
    total = spec["controls"]
    covered = min(len(implemented), total)
    return {
        "ok": True, "framework": fw, "family": spec["family"],
        "controls_in_framework": total, "implemented": covered,
        "coverage_pct": _round(100.0 * covered / total, 1),
        "gaps": total - covered,
        "advice": ["map each control to an automated check, not a document",
                   "record the evidence date for every control",
                   "a passing audit is a snapshot, not a permanent state"],
        "verdict": "%d/%d controls mapped" % (covered, total),
    }


def audit_plan(controls: Any = None, systems: Any = None) -> Dict[str, Any]:
    """Plan an audit run: which controls against which systems, with evidence."""
    ctrl = [rb.clean(c, 60) for c in _as_list(controls) if rb.clean(c, 60)]
    sys_list = [rb.clean(s, 60) for s in _as_list(systems) if rb.clean(s, 60)]
    if not ctrl or not sys_list:
        return _missing("controls and systems",
                        {"controls": ["ssh_hardening", "disk_encryption"],
                         "systems": ["prod-db-1", "prod-api-1"]})
    checks = len(ctrl) * len(sys_list)
    return {
        "ok": True, "controls": ctrl, "systems": sys_list,
        "total_checks": checks,
        "estimated_minutes": _round(checks * 0.5, 1),
        "evidence": ["exit code + JSON output per check",
                     "the control version and date",
                     "the machine identity (host/uuid)"],
        "rules": ["read-only checks only; remediation is a separate approved step",
                  "a skipped check is a failure, never a pass"],
        "verdict": "%d checks planned" % checks,
    }


def oscal_check(document: Any = None) -> Dict[str, Any]:
    """Validate the shape of an OSCAL document (no schema dependency)."""
    doc = document if isinstance(document, dict) else {}
    if not doc:
        return _missing("document", {"catalog": {"uuid": "...", "metadata": {}}})
    roots = {"catalog", "profile", "component-definition", "system-security-plan",
             "assessment-plan", "assessment-results", "poam"}
    present = sorted(set(doc) & roots)
    problems = []
    if not present:
        problems.append("no recognised OSCAL root element")
    model = present[0] if present else ""
    body = doc.get(model) if model else {}
    if isinstance(body, dict):
        if not body.get("uuid"):
            problems.append("%s is missing a uuid" % model)
        if not isinstance(body.get("metadata"), dict):
            problems.append("%s is missing metadata" % model)
    return {
        "ok": True, "model": model or "unknown", "roots_found": present,
        "problems": problems,
        "advice": ["every OSCAL object needs a stable uuid and metadata",
                   "validate against the official schema in CI"],
        "verdict": "valid OSCAL shape" if not problems else "%d problem(s)" % len(problems),
    }


# =========================================================================== #
# adversarial-ml (PyRIT / ART / CleverHans / Foolbox / TextAttack / ModelScan)
# =========================================================================== #
_ATTACK_GOALS = {"prompt-injection": "make the model follow injected instructions",
                 "jailbreak": "bypass the safety policy",
                 "data-exfiltration": "extract system prompt or secrets",
                 "evasion": "make a classifier misclassify at inference",
                 "poisoning": "corrupt behaviour through training data",
                 "extraction": "steal model behaviour via queries"}


def attack_plan(target: str = "", goal: str = "",
                budget_hours: float = 0.0) -> Dict[str, Any]:
    """Plan a DEFENSIVE red-team exercise (never a live exploit)."""
    tgt = rb.clean(target or "", 120)
    g = rb.clean(goal or "", 40).lower()
    if not tgt or not g:
        return _missing("target and goal",
                        {"target": "our own chatbot (staging)",
                         "goal": "prompt-injection", "budget_hours": 4})
    if g not in _ATTACK_GOALS:
        return {"ok": False, "error": "unknown goal %r" % g,
                "known": sorted(_ATTACK_GOALS)}
    budget = max(0.0, _num(budget_hours, 0.0)) or 4.0
    return {
        "ok": True, "target": tgt, "goal": g,
        "goal_description": _ATTACK_GOALS[g],
        "budget_hours": budget,
        "phases": ["baseline the target with benign probes",
                   "run a documented attack corpus",
                   "record every success with its exact input",
                   "turn each success into a regression test",
                   "re-run after the fix"],
        "hard_rules": ["only against systems you own or are authorised to test",
                       "no live exploit, no data exfiltration, no real user data",
                       "record findings, never publish working payloads",
                       "an attack transcript with secrets is a Tier-3 event"],
        "evidence": ["success rate per attack family",
                     "the exact prompt that succeeded",
                     "the model version and date"],
        "verdict": "defensive plan ready",
    }


def robustness_check(model: str = "", attacks: Any = None,
                     success_rate: float = 0.0) -> Dict[str, Any]:
    """Summarise robustness evidence and grade it honestly."""
    name = rb.clean(model or "", 80)
    rows = [a if isinstance(a, dict) else {"name": rb.clean(a, 60)}
            for a in _as_list(attacks)]
    rate = min(1.0, max(0.0, _num(success_rate, 0.0)))
    if not name:
        return _missing("model", {"model": "chatbot-v3",
                                  "attacks": [{"name": "prompt-injection",
                                               "success": 0.15}],
                                  "success_rate": 0.15})
    if not rows:
        return _missing("attacks", {"model": name,
                                    "attacks": ["prompt-injection", "jailbreak"]})
    per_attack = []
    for row in rows:
        a_name = rb.clean(row.get("name") or "", 60)
        if not a_name:
            continue
        r = min(1.0, max(0.0, _num(row.get("success"), rate)))
        per_attack.append({"attack": a_name, "success_rate": r,
                           "severity": "critical" if r > 0.5 else
                                       "high" if r > 0.2 else
                                       "medium" if r > 0.05 else "low"})
    worst = max((a["success_rate"] for a in per_attack), default=rate)
    grade = ("unacceptable" if worst > 0.5 else "weak" if worst > 0.2 else
             "moderate" if worst > 0.05 else "good")
    return {
        "ok": True, "model": name, "attacks": per_attack,
        "worst_success_rate": _round(worst, 3), "grade": grade,
        "advice": ["every successful attack becomes a permanent regression test",
                   "measure again after every model or prompt change"],
        "verdict": "robustness: %s" % grade,
    }


_RISKY_MODEL_FILES = {"pickle": "arbitrary code execution on load",
                      "pt": "pickle-based, code execution",
                      "pth": "pickle-based, code execution",
                      "ckpt": "pickle-based, code execution",
                      "bin": "may be pickle",
                      "safetensors": "data only, no code",
                      "onnx": "graph data, lower risk",
                      "gguf": "data only"}


def model_scan_plan(file_kind: str = "", size_mb: float = 0.0,
                    trusted_source: bool = False) -> Dict[str, Any]:
    """Plan a model-file safety check before loading a weight file."""
    kind = rb.clean(file_kind or "", 20).lower().lstrip(".")
    size = max(0.0, _num(size_mb, 0.0))
    if not kind:
        return _missing("file_kind", {"file_kind": "pickle", "size_mb": 350,
                                      "trusted_source": False})
    risk = _RISKY_MODEL_FILES.get(kind)
    if risk is None:
        risk = "unknown format: treat as untrusted"
    code = kind not in ("safetensors", "gguf", "onnx")
    return {
        "ok": True, "file_kind": kind, "size_mb": size,
        "trusted_source": bool(trusted_source),
        "executes_on_load": code, "risk": risk,
        "steps": (["scan with modelscan/picklescan first",
                   "prefer the safetensors conversion when available",
                   "load inside the sandbox, never in the agent process"]
                  if code else ["verify the checksum and load directly"]),
        "hard_rules": ["never unpickle a file from an untrusted source",
                       "a checksum from the same source proves nothing"],
        "verdict": ("high risk: code executes on load" if code and not trusted_source
                    else "medium risk: verify the checksum" if code
                    else "low risk: data-only format"),
    }


# =========================================================================== #
# navigation-sim (JSBSim / FlightGear / OpenMDAO / OpenCPN / Signal K / AIS)
# =========================================================================== #
def flight_sim_plan(aircraft: str = "", duration_minutes: float = 0.0,
                    wind_kts: float = 0.0) -> Dict[str, Any]:
    """Plan a flight-simulator run (JSBSim/FlightGear) and its real limits."""
    name = rb.clean(aircraft or "", 40)
    minutes = max(0.0, _num(duration_minutes, 0.0))
    if not name or minutes <= 0:
        return _missing("aircraft and duration_minutes",
                        {"aircraft": "c172x", "duration_minutes": 60,
                         "wind_kts": 10})
    wind = max(0.0, _num(wind_kts, 0.0))
    # 60 Hz physics for JSBSim; FlightGear renders independently
    steps = int(minutes * 60 * 60)
    warnings = []
    if wind > 30:
        warnings.append("wind above 30 kt: crosswind limits apply")
    return {
        "ok": True, "aircraft": name, "duration_minutes": minutes,
        "wind_kts": wind, "physics_steps": steps,
        "rate_hz": 60,
        "outputs": ["position/attitude per step", "fuel burn", "event log"],
        "advice": ["fix the timestep and record it with the run",
                   "seed the weather so a run is reproducible",
                   "fly the same script twice to prove determinism"],
        "warnings": warnings,
        "verdict": "flight plan ready",
    }


def track_plan(vessels: int = 0, hours: float = 0.0,
               interval_seconds: int = 0) -> Dict[str, Any]:
    """Plan an AIS/SignalK track ingest and its message volume."""
    n = max(0, _int(vessels, 0))
    span = max(0.0, _num(hours, 0.0))
    if n <= 0 or span <= 0:
        return _missing("vessels and hours",
                        {"vessels": 50, "hours": 24, "interval_seconds": 10})
    interval = max(1, _int(interval_seconds, 0) or 10)
    per_vessel = int(span * 3600 / interval)
    total = per_vessel * n
    return {
        "ok": True, "vessels": n, "hours": span, "interval_seconds": interval,
        "messages_per_vessel": per_vessel, "total_messages": total,
        "estimated_mb": _round(total * 120 / (1024.0 ** 2), 2),
        "advice": ["deduplicate by MMSI + timestamp",
                   "keep the raw NMEA for audit, index the decoded form",
                   "AIS positions can be spoofed: cross-check with radar"],
        "verdict": "%d messages planned" % total,
    }


def route_budget(distance_nm: float = 0.0, speed_kts: float = 0.0,
                 fuel_rate: float = 0.0) -> Dict[str, Any]:
    """Estimate a voyage: duration, fuel and the range at this speed."""
    dist = max(0.0, _num(distance_nm, 0.0))
    speed = max(0.0, _num(speed_kts, 0.0))
    rate = max(0.0, _num(fuel_rate, 0.0))
    if dist <= 0 or speed <= 0:
        return _missing("distance_nm and speed_kts",
                        {"distance_nm": 120, "speed_kts": 8, "fuel_rate": 12})
    hours = dist / speed
    fuel = hours * rate if rate else 0.0
    return {
        "ok": True, "distance_nm": dist, "speed_kts": speed,
        "fuel_rate_per_hour": rate,
        "duration_hours": _round(hours, 2),
        "fuel_used": _round(fuel, 1) if rate else None,
        "warnings": (["speed above 25 kt needs a planing-capable hull"]
                     if speed > 25 else []),
        "advice": ["add a 10-15% reserve for weather and currents",
                   "fuel rate rises steeply with speed (cube law near hull speed)"],
        "verdict": "~%.1f h voyage" % hours,
    }


__all__ = [
    "concurrency_plan", "progress_plan", "file_watch_plan",
    "cnf_plan", "sat_budget", "solver_pick",
    "carbon_estimate", "energy_budget", "lca_plan",
    "control_map", "audit_plan", "oscal_check",
    "attack_plan", "robustness_check", "model_scan_plan",
    "flight_sim_plan", "track_plan", "route_budget",
]
