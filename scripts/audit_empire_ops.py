"""Audit every op of every empire integration with real sample inputs.

For each of the 550 repos and each declared op, this builds a plausible input
payload from the op's parameter names, runs the op, and records the result.
No mocks: the same code path the agent hits is exercised.

Run:  python scripts/audit_empire_ops.py            # summary + failures
      python scripts/audit_empire_ops.py --json     # machine-readable dump
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er  # noqa: E402

# deterministic, meaningful sample inputs keyed by parameter name
SAMPLES = {
    # B3 extras: curated values for params the shared table did not cover
    "resource": {"resourceType": "Patient", "id": "p1", "gender": "female",
                 "birthDate": "2012-05-01",
                 "identifier": [{"system": "urn:mrn", "value": "MRN-1"}],
                 "name": [{"family": "Khan", "given": ["Ali"]}]},
    "message": "MSH|^~\\&|SND|RCV|20240101||ADT^A01|1|P|2.5\r"
               "PID|1||12345||Khan^Ali||20120501|M",
    "doi": "https://doi.org/10.1000/XYZ123",
}


_BATCH_SAMPLES = None

# real inputs for the two domains added by Hassan's 547 list (2026-12-06)
LESSON_SAMPLES = {
    "catalog_search": {
        "entries": [{"name": "Public APIs", "description": "free APIs for developers",
                     "url": "https://example.org/public-apis", "tags": ["api", "free"]},
                    {"name": "Awesome Rust", "description": "curated rust crates",
                     "url": "https://example.org/awesome-rust", "tags": ["rust"]}],
        "query": "free api for developers", "k": 3, "tags": ["api"]},
    "catalog_entry": {"name": "Public APIs", "description": "free APIs",
                      "url": "https://example.org", "license": "MIT",
                      "tags": ["api", "free"], "category": "dev"},
    "catalog_audit": {
        "entries": [{"name": "A", "url": "https://a.example"},
                    {"name": "A", "url": "https://a.example/"},
                    {"name": "B", "url": "http://b.example"}],
        "required": ["name", "url"]},
    "scene_plan": {"images": 24, "method": "gaussian_splatting",
                   "quality": "balanced", "gpu_mb": 8192},
    "splat_budget": {"gaussians": 2000000, "bytes_per_gaussian": 236,
                     "budget_mb": 8192, "target_fps": 60},
    "camera_plan": {"views": 36, "radius": 2.0, "height": 0.0,
                    "mode": "orbit", "fov_deg": 50},
}


def _batch_samples() -> dict:
    """Real per-op inputs for the batch #221-#860 ops (one source of truth).

    The smoke runner (`scripts/smoke_batch_221_860_ops.py`) owns the curated
    inputs, so the audit and the smoke test exercise exactly the same calls —
    no second copy of the samples can drift.
    """
    global _BATCH_SAMPLES
    if _BATCH_SAMPLES is not None:
        return _BATCH_SAMPLES
    _BATCH_SAMPLES = {}
    try:
        import importlib.util
        path = Path(__file__).with_name("smoke_batch_221_860_ops.py")
        spec = importlib.util.spec_from_file_location("_batch_op_samples", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        cases = getattr(module, "CASES", {})
        if isinstance(cases, dict):
            _BATCH_SAMPLES = cases
    except Exception:
        _BATCH_SAMPLES = {}
    return _BATCH_SAMPLES


OP_SAMPLES = {
    # per-op payloads where the shared param table is ambiguous (B3 domains)
    "report": {"results": [{"task": "a", "passed": True}, {"task": "b", "passed": False}],
               "categories": ["coding", "research"]},
    "routine": {"steps": ["search", "read", "summarize"]},
    "prompt_score": {"prompt": "Summarize the document in three bullets",
                     "examples": [{"input": "text", "output": "bullets"}],
                     "keywords": ["summary", "bullets"]},
    "constraints": {"itinerary": [{"day": 1, "city": "Karachi", "activity": "meeting"}],
                    "constraints": {"budget": 50000, "max_days": 2}},
    "rank": {"candidates": ["Alpha", "Beta", "Gamma"], "goal": "pick the most reliable", "k": 2},
    "citation_parse": {"text": "Khan A, Ali B (2024). Solar panel efficiency. "
                               "Journal of Energy, 12(3), 45-67."},
    "plan": {"task": "plan a product launch", "max_steps": 4, "tools": ["search"]},
    "dag": {"tasks": [{"id": "a", "deps": []}, {"id": "b", "deps": ["a"]},
                      {"id": "c", "deps": ["a", "b"]}]},
}


def payload_for(op: str) -> dict:
    """Build the sample payload from the op's declared params."""
    exact = OP_SAMPLES.get(op)
    if exact:
        return dict(exact)
    lesson = LESSON_SAMPLES.get(op)
    if lesson:
        allowed = set(er.OP_PARAMS.get(op, []))
        filtered = {k: v for k, v in lesson.items() if k in allowed}
        # some ops advertise no params: use the curated sample as-is instead of {}
        return filtered or dict(lesson)
    curated = _batch_samples().get(op)
    if curated:
        allowed = set(er.OP_PARAMS.get(op, []))
        return {k: v for k, v in curated.items() if k in allowed}
    out = {}
    for name in er.OP_PARAMS.get(op, []):
        if name in SAMPLES:
            out[name] = SAMPLES[name]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    rows = []
    failures = []
    ops_total = ops_ok = 0
    for spec in er.specs():
        for op in er.ops_of(spec):
            ops_total += 1
            out = er.run_op(spec, op, **payload_for(op))
            ok = bool(out.get("ok"))
            if ok:
                ops_ok += 1
            else:
                failures.append({"slug": spec["slug"], "op": op,
                                 "error": out.get("error"), "params": er.OP_PARAMS.get(op, [])})
            rows.append({"slug": spec["slug"], "op": op, "ok": ok})
    summary = {"repos": len(er.specs()), "ops_total": ops_total, "ops_ok": ops_ok,
               "ops_failed": ops_total - ops_ok,
               "pass_pct": round(100 * ops_ok / max(1, ops_total), 2)}
    if args.json:
        print(json.dumps({"summary": summary, "failures": failures}, indent=1))
    else:
        print(json.dumps(summary, indent=1))
        for f in failures[:40]:
            print("FAIL %-45s %-16s %s" % (f["slug"][:45], f["op"], f["error"]))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
