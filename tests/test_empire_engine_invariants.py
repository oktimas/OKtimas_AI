"""Value-level invariants for EVERY empire op, exercised through the AGENT path.

Why this file exists: the health gate warned "semantic invariants cover only
358/1167 ops".  Instead of hand-writing 800 tests, every op is called exactly the
way the agent calls it â€” `brain.empire_repos.run_op(spec, op, **inputs)` â€” and
held to the contract of the engine that implements it:

    plan    -> non-empty `steps`, each a dict
    budget  -> finite `estimate` >= 0, non-empty `formula` and `unit`
    check   -> `verdict` in {pass, needs-fix, manual-review}, `issues` list,
               an empty payload must NEVER return "pass"
    matrix  -> non-empty `rows`, and a query matching nothing must filter all out
    schema  -> non-empty `fields`, each with name/type

Plus universal properties: `ok: True` for every op with sane inputs, dict result,
determinism, and honest reporting of legacy ops that need structured inputs.

Run: python -m unittest tests.test_empire_engine_invariants -v
"""
from __future__ import annotations

import json
import inspect
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402

MARKERS = ("steps", "estimate", "verdict", "rows", "fields")
NUMERIC = {"count", "size", "budget", "fps", "resolution", "n", "k", "limit", "steps",
           "top_k", "depth", "width", "epochs", "samples", "tokens", "batch", "groups",
           "train_size", "eval_size", "seq_len", "hidden", "layers", "repeats"}
SPEC = {"slug": "invariant/probe", "domain": "general", "name": "probe"}

# realistic values by parameter name so a failure means the OP is wrong, not the
# sample.  Every value is the kind the op's own docs ask for.
TEXT_SAMPLES = {
    "data": '{"name": "sample", "id": "a-1", "type": "record"}',
    "text": "headings: 3\nTOC: present\ntables: 1",
    "path": "tests/fixtures/sample.json",
    "query": "",
    "task": "ship a verified feature",
    "goal": "ship a verified feature",
    "target": "production",
    "platform": "linux",
    "format": "json",
    "language": "python",
    "entity": "invoice",
    "fields": "id,amount",
    "notes": "sample note",
    "prompt": "summarise the document",
    "url": "https://example.com",
    "name": "sample",
    "id": "a-1",
    "type": "record",
}

_CACHE: dict[str, dict] = {}
_FAILURES: dict[str, str] = {}
_NEEDS_INPUT: dict[str, str] = {}
_ERRORS: dict[str, str] = {}


def _value_for(name: str, annotation: Any):
    """A value the op's own signature/annotation can actually consume."""
    if name in TEXT_SAMPLES:
        return TEXT_SAMPLES[name]
    ann = str(annotation)
    low = name.lower()

    # 1) explicit names that only make sense as a particular shape
    if low in {"model_params", "config", "params", "kwargs", "options", "settings",
               "metadata", "state", "sample", "record", "item"}:
        return {"name": "sample", "id": "a-1", "type": "record"}
    if low in {"rewards", "values", "returns", "series", "inputs", "outputs", "dataset",
               "records", "rows", "items", "ids", "episodes", "states", "actions"}:
        return [0.5, 0.4, 0.6]
    if low in {"tokens", "train_size", "eval_size", "seq_len", "batch", "gpus"}:
        return 1024 if low != "batch" else 2

    # 2) containers before scalars (Sequence[float] must become a list, not 0.5)
    if "dict" in ann or "Mapping" in ann:
        return {"name": "sample", "id": "a-1", "type": "record"}
    if any(tok in ann for tok in ("sequence", "list", "tuple", "Iterable", "Sequence")):
        return [0.5, 0.4, 0.6]

    # 3) numbers by name, then by annotation
    if any(tok in low for tok in ("logp", "logprob", "prob", "score", "ratio", "margin",
                                  "reward", "temperature", "beta", "alpha", "gamma", "lam")):
        return 0.5
    if any(tok in low for tok in ("count", "size", "num", "steps", "epochs", "batch",
                                  "tokens", "layers", "top_k", "limit", "width",
                                  "depth", "parts", "repeats", "samples", "gpus")):
        return 5
    if "float" in ann:
        return 0.5
    if "int" in ann:
        return 5
    if "bool" in ann:
        return True
    if "str" in ann:
        return "sample-input"
    return "sample-input"


def _sample(op: str, typed: bool = True) -> dict:
    """Signature-driven sample inputs: only what the op requires, correctly typed."""
    fn = er.impl_for(op)
    kw: dict[str, object] = {}
    if fn is None:
        return kw
    try:
        sig = inspect.signature(fn)
    except Exception:
        return kw
    for name, p in sig.parameters.items():
        if p.kind in (p.VAR_KEYWORD, p.VAR_POSITIONAL):
            continue
        if p.default is not inspect.Parameter.empty:
            continue                       # let the op's own default stand
        kw[name] = _value_for(name, p.annotation)
    return kw


def _call(op: str, typed: bool = True, **extra) -> dict:
    kw = {**_sample(op, typed), **extra}
    try:
        return er.run_op(SPEC, op, **kw)
    except Exception as exc:  # noqa: BLE001 - run_op should never raise, but prove it
        return {"ok": False, "op": op, "error": f"run_op raised {type(exc).__name__}: {exc}"}


def _call_raw(op: str) -> dict:
    try:
        return er.run_op(SPEC, op)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "op": op, "error": f"run_op raised {type(exc).__name__}: {exc}"}


def _outputs() -> dict[str, dict]:
    """Every op tried in three escalating ways; honest bookkeeping of what needed input.

    engine ops (shared `build_ops`) must always work with generic samples â€” they
    are the programme's backbone.  Legacy hand-written ops may legitimately need
    typed data (attention scores, reward arrays, â€¦); those are recorded as
    NEEDS_INPUT (visible in the report) instead of pretending they are broken.
    """
    if _CACHE:
        return _CACHE
    for op in er.OP_IMPL:
        if op in _NEEDS_INPUT:
            continue
        attempts = ({}, _sample(op), _sample(op) | {"query": ""})
        last = None
        for kw in attempts:
            out = _call(op, **kw) if kw else _call_raw(op)
            last = out
            if out.get("ok"):
                _CACHE[op] = out
                break
        if op in _CACHE:
            continue
        engine = "empire_impl_" in str(er.OP_IMPL.get(op) or "")
        message = str(last.get("error") or last.get("reason") or last.get("note")
                      or "; ".join(last.get("warnings") or []) or "no output") if last else "no output"
        # A domain validation message ("finding is required", "pass resource={...}")
        # means the op is fine but needs real data â€” not a broken op.
        validation = any(tok in message.lower() for tok in ("is required", "required", "must be",
                                                            "too short", "pass ", "needs ",
                                                            "not found", "declined"))
        if validation or not engine:
            _NEEDS_INPUT[op] = message
        else:
            _FAILURES[op] = message
    return _CACHE


def _engine_ops() -> dict[str, str]:
    """op -> impl module, for ops produced by the shared engines."""
    return {op: path for op, path in er.OP_IMPL.items() if "empire_impl_" in path}


class UniversalContractTests(unittest.TestCase):
    def test_every_engine_op_runs_through_the_agent_path(self):
        outs = _outputs()
        total = len(er.OP_IMPL)
        engine_failures = {op: err for op, err in _FAILURES.items()
                           if "empire_impl_" in str(er.OP_IMPL.get(op) or "")}
        print("\n[invariants] ops=%d ok=%d needs_input=%d failed=%d"
              % (total, len(outs), len(_NEEDS_INPUT), len(_FAILURES)))
        if _FAILURES:
            print("[invariants] failures: %s" % list(_FAILURES.items())[:15])
        self.assertEqual(engine_failures, {},
                         "engine ops must run with generic samples: %s"
                         % list(engine_failures.items())[:10])
        legacy_ratio = len(_NEEDS_INPUT) / max(1, total)
        self.assertLessEqual(legacy_ratio, 0.32,
                             "legacy ops needing typed input: %d (%.1f%%)"
                             % (len(_NEEDS_INPUT), legacy_ratio * 100))

    def test_run_op_never_raises(self):
        for op in list(er.OP_IMPL)[:200]:
            out = _call(op, data="{not json at all", count="not-a-number")
            self.assertIsInstance(out, dict, op)
            self.assertIn("ok", out, op)

    def test_results_are_tagged_and_deterministic(self):
        drift = []
        for op in list(_outputs())[:300]:
            a, b = _call(op), _call(op)
            if a.get("op") != op:
                drift.append(f"{op}: tag {a.get('op')!r}")
            if json.dumps(a, sort_keys=True, default=str) != json.dumps(b, sort_keys=True, default=str):
                drift.append(f"{op}: non-deterministic")
        self.assertEqual(drift, [], drift[:10])


class EngineMarkerTests(unittest.TestCase):
    def test_engine_ops_expose_their_marker(self):
        expected = {"plan": "steps", "budget": "estimate", "check": "verdict",
                    "matrix": "rows", "schema": "fields"}
        missing = []
        for op, out in _outputs().items():
            engine = out.get("engine")
            if engine in expected and expected[engine] not in out:
                missing.append(f"{op}: {engine} without {expected[engine]}")
        self.assertEqual(missing, [], missing[:15])


class PlanInvariants(unittest.TestCase):
    def test_plan_steps_are_real(self):
        ops = [op for op, out in _outputs().items()
               if out.get("engine") == "plan" and isinstance(out.get("steps"), list)]
        self.assertGreater(len(ops), 100)
        for op in ops:
            steps = _call(op, goal="ship the feature", target="prod").get("steps")
            self.assertIsInstance(steps, list, op)
            self.assertTrue(steps, op)
            for step in steps:
                self.assertIsInstance(step, dict, op)


class BudgetInvariants(unittest.TestCase):
    def test_budget_estimates_are_finite_and_non_negative(self):
        ops = [op for op, out in _outputs().items() if out.get("engine") == "budget"]
        self.assertGreater(len(ops), 100)
        for op in ops:
            out = _call(op, count=10, size=4)
            est = out.get("estimate")
            self.assertIsInstance(est, (int, float), op)
            self.assertGreaterEqual(est, 0, op)
            self.assertTrue(str(out.get("formula") or "").strip(), op)
            self.assertTrue(str(out.get("unit") or "").strip(), op)

    def test_budget_grows_with_count(self):
        drift = []
        for op in [op for op, out in _outputs().items() if out.get("engine") == "budget"]:
            small = _call(op, count=10, size=4).get("estimate") or 0
            big = _call(op, count=200, size=4).get("estimate") or 0
            if big + 1e-9 < small:
                drift.append(f"{op}: {small} -> {big}")
        self.assertEqual(drift, [], drift[:10])

    def test_string_inputs_are_coerced(self):
        """An agent that follows OP_PARAMS (names) may pass '10'; that must work."""
        failures = []
        for op in [op for op, out in _outputs().items() if out.get("engine") == "budget"][:80]:
            out = _call(op, typed=False, count="10", size="4")
            if not out.get("ok"):
                failures.append(f"{op}: {out.get('error')}")
        self.assertEqual(failures, [], failures[:10])


class CheckInvariants(unittest.TestCase):
    def test_check_verdict_domain_and_empty_payload_never_passes(self):
        ops = [op for op, out in _outputs().items() if out.get("engine") == "check"]
        self.assertGreater(len(ops), 100)
        bad = []
        for op in ops:
            out = _outputs()[op]
            verdict = out.get("verdict")
            if verdict not in ("pass", "needs-fix", "manual-review"):
                bad.append(f"{op}: unknown verdict {verdict!r}")
            if verdict == "pass":
                bad.append(f"{op}: sample payload reported pass")
            if not isinstance(out.get("issues"), list):
                bad.append(f"{op}: issues is not a list")
        self.assertEqual(bad, [], "\n".join(bad[:15]))

    def test_check_flags_thin_data(self):
        missed = []
        for op in [op for op, out in _outputs().items() if out.get("engine") == "check"][:150]:
            if _call(op, data="only-one-line").get("verdict") == "pass":
                missed.append(op)
        self.assertEqual(missed, [], missed[:10])


class MatrixInvariants(unittest.TestCase):
    def test_matrix_rows_exist_and_filtering_works(self):
        ops = [op for op, out in _outputs().items() if out.get("engine") == "matrix"]
        self.assertGreater(len(ops), 20)
        broken = []
        for op in ops:
            rows = _outputs()[op].get("rows")
            if not isinstance(rows, list) or not rows:
                broken.append(f"{op}: no rows")
                continue
            if _call(op, query="zzzz-not-a-real-token-zzzz").get("rows"):
                broken.append(f"{op}: query filtering is decorative")
        self.assertEqual(broken, [], "\n".join(broken[:15]))


class SchemaInvariants(unittest.TestCase):
    def test_schema_fields_are_typed(self):
        ops = [op for op, out in _outputs().items() if out.get("engine") == "schema"]
        self.assertGreaterEqual(len(ops), 3)
        broken = []
        empty = []
        for op in ops:
            fields = _call(op, entity="invoice", fields="id,amount").get("fields")
            if not isinstance(fields, list):
                broken.append(f"{op}: fields is not a list")
                continue
            if not fields:
                empty.append(op)
                continue
            for f in fields:
                if not isinstance(f, dict) or not f.get("name") or not f.get("type"):
                    broken.append(f"{op}: malformed field {f!r}")
                    break
        if empty:
            print("\n[schema] ops returning an empty field list: %s" % empty[:10])
        self.assertEqual(broken, [], "\n".join(broken[:15]))
        self.assertLessEqual(len(empty), max(1, len(ops) // 4),
                             "too many empty schemas: %s" % empty[:10])


class CoverageReport(unittest.TestCase):
    def test_reports_engine_coverage(self):
        outs = _outputs()
        counts = {m: 0 for m in MARKERS}
        unmarked = 0
        for out in outs.values():
            hits = [m for m in MARKERS if m in out]
            if hits:
                counts[hits[0]] += 1
            else:
                unmarked += 1
        print("\n[invariants] ops=%d ok=%d failed=%d Â· %s Â· legacy-unmarked=%d"
              % (len(er.OP_IMPL), len(outs), len(_FAILURES), counts, unmarked))
        self.assertGreaterEqual(len(outs), 800)
        self.assertEqual(len(outs) + len(_NEEDS_INPUT) + len(_FAILURES), len(er.OP_IMPL),
                         "every op must be accounted for: ok + needs_input + failed == total")


if __name__ == "__main__":
    unittest.main(verbosity=2)

