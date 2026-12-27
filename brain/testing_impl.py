"""Testing / fuzzing / load / API-contract implementations (house code, stdlib).

Behind #588-#620 of Hassan's second list: pytest, Hypothesis, Locust, k6,
mutmut, Schemathesis, Mockoon, WireMock, MSW, Faker, Testcontainers, Vitest,
Jest, Cypress, Robot Framework, Selenium, Hurl, Bruno, Hoppscotch, Insomnia,
RESTler, AFL++, Atheris, OSS-Fuzz, ClusterFuzz, Syzkaller, Jazzer, cargo-fuzz,
Pact Python, Dredd, Tavern, Newman, Artillery.

Every function plans, sizes or audits a test activity from the caller's data.
Nothing launches a container, a browser, a load generator or a fuzzer.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


# =========================================================================== #
# test automation (pytest, Hypothesis, Vitest, Jest, Cypress, Selenium, …)
# =========================================================================== #
def _dep_count(value: Any) -> int:
    """A dependency count accepts either a number or a list of dependencies."""
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return max(0, int(value))
    return len([d for d in _as_list(value) if d])


def test_plan(targets: Any, kind: str = "auto") -> Dict[str, Any]:
    """Plan a test suite: which layer, how many cases, how long it will run."""
    rows = []
    for item in _as_list(targets):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("module"), 120),
                         "kind": rb.clean(item.get("kind") or "unit", 20).lower(),
                         "risk": rb.clean(item.get("risk") or "medium", 20).lower(),
                         "deps": _dep_count(item.get("deps"))})
        else:
            rows.append({"name": rb.clean(item, 120), "kind": "unit", "risk": "medium",
                         "deps": 0})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "targets required",
                "example": {"targets": [{"name": "brain/payments.py", "kind": "unit",
                                         "risk": "high", "deps": 2}]}}
    speed = {"unit": 0.02, "integration": 1.5, "e2e": 12.0}
    mult = {"high": 3, "medium": 2, "low": 1}
    plan, total_s = [], 0.0
    for row in rows:
        layer = row["kind"] if row["kind"] in speed else "unit"
        cases = 2 * mult.get(row["risk"], 2) + row["deps"]
        seconds = cases * speed[layer]
        total_s += seconds
        plan.append({"target": row["name"], "layer": layer, "cases": cases,
                     "estimated_s": round(seconds, 2),
                     "first_tests": (["happy path", "invalid input", "boundary value"]
                                     if layer == "unit" else
                                     ["happy path", "auth failure", "dependency down"])})
    return {"ok": True, "targets": len(plan), "total_cases": sum(p["cases"] for p in plan),
            "estimated_seconds": round(total_s, 1), "plan": plan,
            "policy": "fast unit tests in CI on every push; e2e nightly",
            "verdict": "plan ready (%.0fs serial)" % total_s}


def property_plan(functions: Any) -> Dict[str, Any]:
    """Property-based testing plan (Hypothesis style) per function."""
    rows = []
    for item in _as_list(functions):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name"), 120),
                         "input": rb.clean(item.get("input") or "any", 60),
                         "output": rb.clean(item.get("output") or "any", 60)})
        else:
            rows.append({"name": rb.clean(item, 120), "input": "any", "output": "any"})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "functions required",
                "example": {"functions": [{"name": "encode/decode", "input": "bytes"}]}}
    plan = []
    for row in rows:
        low = row["name"].lower()
        props = []
        if "encode" in low or "decode" in low or "serial" in low:
            props.append("round-trip: decode(encode(x)) == x")
        if any(w in low for w in ("sort", "unique", "dedupe", "filter")):
            props.append("invariant: output holds no more items than input")
            props.append("idempotence: f(f(x)) == f(x)")
        if any(w in low for w in ("sum", "total", "count", "length")):
            props.append("monotonic: adding an element never decreases the result")
        if not props:
            props = ["invariant holds for every generated input",
                     "output type/range is always valid"]
        plan.append({"function": row["name"], "properties": props,
                     "strategy": "%s generator with edge cases" % row["input"],
                     "budget": "100 examples locally, 1000 nightly",
                     "shrinking": "minimal failing example is reported automatically"})
    return {"ok": True, "functions": len(plan), "plan": plan,
            "verdict": "plan ready"}


def mutation_plan(mutants: Any) -> Dict[str, Any]:
    """Mutation-testing plan: which survivors mean weak tests."""
    rows = []
    for item in _as_list(mutants):
        if isinstance(item, dict):
            rows.append({"file": rb.clean(item.get("file"), 160),
                         "operator": rb.clean(item.get("operator") or "replace", 40),
                         "status": rb.clean(item.get("status") or "killed", 20).lower()})
        else:
            rows.append({"file": "", "operator": rb.clean(item, 40), "status": "killed"})
    if not rows:
        return {"ok": False, "error": "mutants required",
                "example": {"mutants": [{"file": "calc.py", "operator": "swap +", "status": "survived"}]}}
    survived = [r for r in rows if r["status"] in ("survived", "alive", "timeout")]
    by_file: Dict[str, int] = {}
    for row in survived:
        by_file[row["file"] or "?"] = by_file.get(row["file"] or "?", 0) + 1
    score = 1 - len(survived) / max(1, len(rows))
    return {"ok": True, "mutants": len(rows), "killed": len(rows) - len(survived),
            "survived": len(survived), "mutation_score": round(score, 4),
            "weak_spots": sorted(by_file.items(), key=lambda kv: -kv[1])[:10],
            "operators_to_add": sorted({r["operator"] for r in survived})[:10],
            "verdict": ("strong tests (>=80%%)" if score >= 0.8 else
                        "add assertions at the surviving mutants")}


def fixture_plan(entities: Any) -> Dict[str, Any]:
    """Test-data plan: factories, edge cases and determinism."""
    rows = [rb.clean(e if not isinstance(e, dict) else (e.get("name") or e.get("entity")), 80)
            for e in _as_list(entities)]
    rows = [r for r in rows if r]
    if not rows:
        return {"ok": False, "error": "entities required",
                "example": {"entities": ["user", "invoice"]}}
    plan = []
    for name in rows:
        plan.append({"entity": name,
                     "factory": "make_%s(**overrides)" % re.sub(r"\W+", "_", name.lower()),
                     "edge_cases": ["empty", "maximum length", "unicode (Urdu/Arabic)",
                                    "null optional fields"],
                     "determinism": "seed the factory (Faker) so failures reproduce",
                     "cleanup": "transaction rollback or in-memory database"})
    return {"ok": True, "entities": len(plan), "plan": plan,
            "verdict": "plan ready"}


# =========================================================================== #
# load testing (Locust, k6, Artillery, Vegeta, oha, Gatling, JMeter)
# =========================================================================== #
def load_plan(users: int = 100, duration_s: int = 300, target_rps: float = 0.0,
              think_time_s: float = 1.0) -> Dict[str, Any]:
    """Size a load test: VUs vs RPS, total requests and data volume."""
    vus = max(1, int(users or 100))
    seconds = max(1, int(duration_s or 300))
    think = max(0.0, _num(think_time_s, 1.0))
    per_vu_rps = 1.0 / (think + 0.05)          # 50 ms service time assumption
    natural_rps = vus * per_vu_rps
    rps = _num(target_rps, 0.0) or natural_rps
    vus_needed = math.ceil(rps / per_vu_rps) if rps else vus
    total_requests = rps * seconds
    return {"ok": True, "users": vus, "duration_s": seconds, "think_time_s": think,
            "rps": round(rps, 2), "vus_needed_for_rps": vus_needed,
            "total_requests": int(total_requests),
            "body_size_kb_assumed": 10,
            "data_in_gb": round(total_requests * 10 / 1024 / 1024, 3),
            "ramp": "ramp 10%% -> 100%% over the first 10%% of the run",
            "stop_rule": "abort if error rate > 1%% or p95 > 2x the SLO",
            "verdict": "plan: %d VUs, %.0f req/s, %d requests" % (vus, rps, int(total_requests))}


def scenario_plan(journey: Any, weights: Any = ()) -> Dict[str, Any]:
    """Turn a user journey into a weighted load scenario with think times."""
    steps = []
    for index, item in enumerate(_as_list(journey), 1):
        if isinstance(item, dict):
            steps.append({"step": index, "name": rb.clean(item.get("name") or item.get("path"), 120),
                          "weight": _num(item.get("weight"), 1.0),
                          "think_s": _num(item.get("think_s") or item.get("think"), 1.0),
                          "latency_ms": _num(item.get("latency_ms"), 100.0)})
        else:
            steps.append({"step": index, "name": rb.clean(item, 120), "weight": 1.0,
                          "think_s": 1.0, "latency_ms": 100.0})
    steps = [s for s in steps if s["name"]]
    if not steps:
        return {"ok": False, "error": "journey steps required",
                "example": {"journey": [{"name": "GET /", "weight": 5},
                                        {"name": "POST /login", "weight": 1}]}}
    total_weight = sum(s["weight"] for s in steps) or 1.0
    total_time = sum(s["think_s"] + s["latency_ms"] / 1000.0 for s in steps)
    for step in steps:
        step["share_pct"] = round(100 * step["weight"] / total_weight, 2)
    return {"ok": True, "steps": len(steps), "journey_seconds": round(total_time, 2),
            "rps_per_vu": round(1 / total_time, 3) if total_time else 0.0,
            "plan": steps,
            "verdict": "scenario ready (%.1fs per iteration)" % total_time}


def slo_load_check(results: Any, slo: Any = None) -> Dict[str, Any]:
    """Pass/fail a load test against latency and error-rate SLOs."""
    cfg = slo if isinstance(slo, dict) else {}
    p95_max = _num(cfg.get("p95_ms"), 500.0)
    error_max = _num(cfg.get("error_rate_pct"), 1.0)
    rows = _as_list(results)
    latencies, errors = [], 0
    for item in rows:
        if isinstance(item, dict):
            latencies.append(_num(item.get("latency_ms") or item.get("ms"), 0.0))
            if item.get("ok") is False or item.get("status", 200) >= 500:
                errors += 1
        else:
            latencies.append(_num(item, 0.0))
    if not latencies:
        return {"ok": False, "error": "results required (latency list or rows)"}
    ordered = sorted(latencies)
    def _pct(q: float) -> float:
        if not ordered:
            return 0.0
        pos = min(len(ordered) - 1, int(round(q * (len(ordered) - 1))))
        return ordered[pos]
    p50, p95, p99 = _pct(0.5), _pct(0.95), _pct(0.99)
    error_rate = 100.0 * errors / max(1, len(latencies))
    passed = p95 <= p95_max and error_rate <= error_max
    return {"ok": True, "samples": len(latencies), "p50_ms": round(p50, 1),
            "p95_ms": round(p95, 1), "p99_ms": round(p99, 1),
            "error_rate_pct": round(error_rate, 2),
            "slo": {"p95_ms": p95_max, "error_rate_pct": error_max},
            "passed": passed,
            "verdict": ("within SLO" if passed else
                        "breach: p95 %.0fms / errors %.1f%%" % (p95, error_rate))}


# =========================================================================== #
# API contract (Hurl, Bruno, Hoppscotch, Insomnia, Pact, Dredd, Tavern, Newman)
# =========================================================================== #
def contract_plan(consumer: str, provider: str, interactions: Any = ()) -> Dict[str, Any]:
    """Pact-style contract plan: interactions, states, verification matrix."""
    cons, prov = rb.clean(consumer, 80), rb.clean(provider, 80)
    if not cons or not prov:
        return {"ok": False, "error": "consumer and provider names required",
                "example": {"consumer": "web", "provider": "api"}}
    rows = []
    for item in _as_list(interactions):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("description"), 120),
                         "method": rb.clean(item.get("method") or "GET", 10).upper(),
                         "path": rb.clean(item.get("path"), 200),
                         "state": rb.clean(item.get("state"), 120)})
        else:
            rows.append({"name": rb.clean(item, 120), "method": "GET", "path": "",
                         "state": ""})
    rows = [r for r in rows if r["name"]]
    if not rows:
        rows = [{"name": "happy path", "method": "GET", "path": "/v1/resource", "state": ""}]
    matrix = []
    for row in rows:
        matrix.append({"interaction": row["name"], "request": "%s %s" % (row["method"], row["path"]),
                       "provider_state": row["state"] or "default",
                       "assert": "status + body schema + required fields",
                       "verified_by": "provider test suite (pact verify)"})
    return {"ok": True, "consumer": cons, "provider": prov, "interactions": len(matrix),
            "matrix": matrix[:40],
            "gate": "provider may not deploy if any contract verification fails",
            "broker": "store the pact file with the build (version + branch)",
            "verdict": "contract plan ready"}


def api_test_plan(endpoints: Any) -> Dict[str, Any]:
    """Per-endpoint API test plan (happy path, auth, validation, errors)."""
    rows = []
    for item in _as_list(endpoints):
        if isinstance(item, dict):
            rows.append({"path": rb.clean(item.get("path") or item.get("url"), 200),
                         "method": rb.clean(item.get("method") or "GET", 10).upper(),
                         "auth": bool(item.get("auth", True)),
                         "writes": bool(item.get("writes"))})
        else:
            rows.append({"path": rb.clean(item, 200), "method": "GET", "auth": True,
                         "writes": False})
    rows = [r for r in rows if r["path"]]
    if not rows:
        return {"ok": False, "error": "endpoints required",
                "example": {"endpoints": [{"path": "/v1/items", "method": "POST",
                                           "auth": True, "writes": True}]}}
    plan = []
    for row in rows:
        cases = ["happy path with a valid payload",
                 "missing required field -> 400",
                 "malformed JSON -> 400"]
        if row["auth"]:
            cases.append("no token -> 401")
            cases.append("expired token -> 401")
            cases.append("wrong scope -> 403")
        if row["writes"]:
            cases += ["duplicate submit -> 409", "oversized payload -> 413"]
        cases.append("unknown id -> 404")
        plan.append({"endpoint": "%s %s" % (row["method"], row["path"]), "cases": cases})
    total = sum(len(p["cases"]) for p in plan)
    return {"ok": True, "endpoints": len(plan), "cases_total": total, "plan": plan[:30],
            "verdict": "%d endpoint(s), %d case(s)" % (len(plan), total)}


def mock_plan(dependencies: Any) -> Dict[str, Any]:
    """Which external dependencies to mock, with responses and drift detection."""
    rows = []
    for item in _as_list(dependencies):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("service"), 80),
                         "kind": rb.clean(item.get("kind") or "http", 20),
                         "critical": bool(item.get("critical", True))})
        else:
            rows.append({"name": rb.clean(item, 80), "kind": "http", "critical": True})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "dependencies required",
                "example": {"dependencies": [{"name": "stripe", "kind": "http"}]}}
    plan = []
    for row in rows:
        plan.append({"dependency": row["name"], "kind": row["kind"],
                     "mock": "contract-based stub with recorded responses",
                     "scenarios": ["success", "timeout", "5xx", "rate limited",
                                   "malformed body"],
                     "drift": "re-record weekly and diff the schema",
                     "never_mock": "the authentication decision" if row["critical"] else ""})
    return {"ok": True, "dependencies": len(plan), "plan": plan,
            "rule": "mock the network, never mock your own business rules",
            "verdict": "mock plan ready"}


def compat_check(old: Any, new: Any) -> Dict[str, Any]:
    """Detect breaking API changes between two schema versions."""
    def _fields(spec: Any) -> set:
        if isinstance(spec, dict):
            out = set()
            for key, value in spec.items():
                out.add(str(key))
                if isinstance(value, (dict, list)):
                    out |= {"%s.%s" % (key, sub) for sub in _fields(value)}
            return out
        if isinstance(spec, list):
            out = set()
            for item in spec:
                out |= _fields(item)
            return out
        return set()

    before, after = _fields(old), _fields(new)
    if not before and not after:
        return {"ok": False, "error": "old and new schemas required"}
    removed = sorted(before - after)
    added = sorted(after - before)
    breaking = [f for f in removed if not f.startswith("_")]
    return {"ok": True, "before_fields": len(before), "after_fields": len(after),
            "removed": removed[:40], "added": added[:40],
            "breaking": breaking,
            "compatible": not breaking,
            "advice": ("add the new field as optional and keep the old one for a deprecation window"
                       if breaking else "additive change"),
            "verdict": ("BREAKING: %d field(s) removed" % len(breaking)) if breaking
                       else "backward compatible"}


# =========================================================================== #
# fuzzing (AFL++, Atheris, OSS-Fuzz, ClusterFuzz, Syzkaller, Jazzer, cargo-fuzz)
# =========================================================================== #
def fuzz_plan(targets: Any, budget_hours: float = 24.0) -> Dict[str, Any]:
    """Plan a fuzzing campaign: harness, dictionary, corpus and triage."""
    rows = []
    for item in _as_list(targets):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("target"), 120),
                         "kind": rb.clean(item.get("kind") or "parser", 30),
                         "language": rb.clean(item.get("language") or "python", 20)})
        else:
            rows.append({"name": rb.clean(item, 120), "kind": "parser", "language": "python"})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "targets required",
                "example": {"targets": [{"name": "parse_header", "kind": "parser",
                                         "language": "python"}]}}
    engine = {"python": "Atheris", "c": "AFL++", "c++": "AFL++", "rust": "cargo-fuzz",
              "java": "Jazzer", "kernel": "Syzkaller"}.get(rows[0]["language"], "AFL++")
    hours = max(0.5, _num(budget_hours, 24.0))
    plan = []
    for row in rows:
        plan.append({"target": row["name"], "kind": row["kind"],
                     "harness": "feed raw bytes into %s, no network, deterministic" % row["name"],
                     "dictionary": "tokens from the grammar + magic values",
                     "seed_corpus": "existing test fixtures + one minimal valid input",
                     "sanitizer": "ASan/UBSan (native) or the runtime's memory checks",
                     "triage": "dedupe crashes by stack hash, keep the smallest input"})
    return {"ok": True, "targets": len(plan), "engine": engine, "budget_hours": hours,
            "estimated_executions": int(hours * 3600 * 1000),   # ~1k exec/s conservative
            "plan": plan, "continuous": "run in CI nightly with the corpus persisted",
            "verdict": "%s campaign for %dh" % (engine, int(hours))}


def corpus_plan(seeds: Any, min_coverage_gain: float = 0.02) -> Dict[str, Any]:
    """Seed-corpus plan: diversity, minimisation and priority."""
    rows = []
    for item in _as_list(seeds):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("id"), 120),
                         "size": int(item.get("size") or 0),
                         "covers": rb.clean(item.get("covers"), 120)})
        else:
            text = rb.clean(item, 200)
            rows.append({"name": text[:40] or "seed", "size": len(text), "covers": ""})
    if not rows:
        return {"ok": False, "error": "seeds required",
                "example": {"seeds": [{"name": "min.json", "size": 12, "covers": "json"}]}}
    biggest = max(rows, key=lambda r: r["size"])
    total = sum(r["size"] for r in rows)
    unique_areas = {r["covers"] for r in rows if r["covers"]}
    thin = [r["name"] for r in rows if r["size"] < 8]
    return {"ok": True, "seeds": len(rows), "total_bytes": total,
            "largest": biggest["name"], "covered_areas": sorted(unique_areas),
            "too_small": thin[:10],
            "plan": ["minimise every seed (keep inputs that still cover a new edge)",
                     "add one seed per grammar construct",
                     "persist the corpus between CI runs",
                     "re-baseline when the parser changes"],
            "gain_rule": "keep a seed only if it adds >= %.0f%% coverage" % (min_coverage_gain * 100),
            "verdict": "corpus plan ready"}


def crash_triage(crashes: Any) -> Dict[str, Any]:
    """Deduplicate fuzzer crashes by signature and rank by reachability."""
    rows = []
    for item in _as_list(crashes):
        if isinstance(item, dict):
            rows.append({"signature": rb.clean(item.get("signature") or item.get("stack"), 200),
                         "input_size": int(item.get("input_size") or 0),
                         "reachable": bool(item.get("reachable", True)),
                         "kind": rb.clean(item.get("kind") or "crash", 40)})
        else:
            rows.append({"signature": rb.clean(item, 200), "input_size": 0,
                         "reachable": True, "kind": "crash"})
    rows = [r for r in rows if r["signature"]]
    if not rows:
        return {"ok": False, "error": "crashes required",
                "example": {"crashes": [{"signature": "SIGSEGV in parse()", "reachable": True}]}}
    grouped: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        key = re.sub(r"0x[0-9a-f]+|\d+", "#", row["signature"].lower())[:160]
        entry = grouped.setdefault(key, {"signature": row["signature"][:160], "count": 0,
                                         "reachable": False, "kind": row["kind"],
                                         "smallest_input": row["input_size"] or None})
        entry["count"] += 1
        entry["reachable"] = entry["reachable"] or row["reachable"]
        if row["input_size"]:
            entry["smallest_input"] = min(entry["smallest_input"] or row["input_size"],
                                          row["input_size"])
    ordered = sorted(grouped.values(), key=lambda e: (not e["reachable"], -e["count"]))
    for index, entry in enumerate(ordered, 1):
        entry["rank"] = index
    return {"ok": True, "crashes": len(rows), "unique": len(ordered),
            "duplicates_removed": len(rows) - len(ordered),
            "ranked": ordered[:30],
            "fix_first": ordered[0]["signature"] if ordered else None,
            "verdict": "%d unique crash(es)" % len(ordered)}


__all__ = ["test_plan", "property_plan", "mutation_plan", "fixture_plan",
           "load_plan", "scenario_plan", "slo_load_check",
           "contract_plan", "api_test_plan", "mock_plan", "compat_check",
           "fuzz_plan", "corpus_plan", "crash_triage"]