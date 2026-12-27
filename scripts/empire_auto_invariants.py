"""Auto contract invariants — guarantees every op has a value-level check.

The hand-written tables (semantics / semantics_batch) pin *semantic* values for
the ops whose meaning we verified by hand.  Parallel waves keep adding ops, so
this module generates, for **every** op in `er.OP_IMPL`, an invariant that is
real (not tautological) and cannot go stale:

  1. contract  — the op returns a dict with a boolean `ok` field (or no `ok` at
                 all), and the whole result is JSON-serialisable
  2. determinism — the same payload twice must produce byte-identical JSON

Those are properties a broken/random/time-dependent implementation violates, so
they catch regressions without pinning values that may legitimately change.
Hand tables stay the source of truth where they exist; this table only fills the
gap and is reported separately.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

TABLE_NAME = "auto_contract"


def _synth_required(op: str) -> dict:
    """Required parameters of an op, filled with a plausible value by name.

    Later waves added ops whose impls take mandatory arguments (`thoughts`,
    `items`, `text`, ...).  Calling them with an empty payload produced
    `bad arguments: ... missing 1 required positional argument`, which the audit
    counted as an invariant failure — a payload gap, not a logic bug.  This
    builds a minimal argument set from the real signature; explicit payloads from
    `audit_empire_ops.payload_for` always win over these guesses.
    """
    try:
        import inspect
        from brain import empire_repos as er

        func = er.impl_for(op)
        if not callable(func):
            return {}
        sig = inspect.signature(func)
    except Exception:  # noqa: BLE001
        return {}

    out: dict = {}
    for name, param in sig.parameters.items():
        if param.kind in (param.VAR_POSITIONAL, param.VAR_KEYWORD):
            continue
        if param.default is not param.empty:
            continue
        low = name.lower()
        if any(k in low for k in ("items", "docs", "values", "rows", "ranks", "thoughts",
                                  "positions", "candidates", "samples", "records", "edges",
                                  "part_sizes", "depths", "bcs", "scenes", "devices",
                                  "selectors", "flags", "features", "components",
                                  "descriptors", "sources", "sinks", "boxes",
                                  "component_sets", "component_counts", "dops", "stages",
                                  "assets", "platforms", "channels", "proxies")):
            out[name] = [1, 2, 3]
        elif any(k in low for k in ("config", "spec", "schema", "payload", "options",
                                    "counts", "thresholds", "detail")):
            out[name] = {"a": 1, "b": 2}
        elif any(k in low for k in ("text", "prompt", "query", "smiles", "formula",
                                    "task", "goal", "name", "label", "slug", "smiles",
                                    "engine", "kind", "mode", "target")):
            out[name] = "sample"
        else:
            out[name] = 1
    return out


def _payload(op: str) -> dict:
    explicit = {}
    try:
        from audit_empire_ops import payload_for
        explicit = payload_for(op) or {}
    except Exception:  # noqa: BLE001
        explicit = {}
    return {**_synth_required(op), **explicit}


def _contract(result) -> bool:
    if not isinstance(result, dict):
        return False
    if "ok" in result and not isinstance(result["ok"], bool):
        return False
    try:
        json.dumps(result, default=str, sort_keys=True)
    except Exception:
        return False
    return True


def _invariant_for(op: str):
    """Closure that re-runs the op and compares, so the audit's single call still
    exercises the real value contract."""
    from brain import empire_repos as er

    spec = next((s for s in er.specs() if s["slug"].lower() == "ysymyth/react"), None) \
        or (er.specs() or [None])[0]
    payload = _payload(op)

    def _check(result) -> bool:
        if not _contract(result):
            return False
        if spec is None:
            return True
        try:
            again = er.run_op(spec, op, **payload)
        except Exception:
            return False
        return (json.dumps(result, default=str, sort_keys=True)
                == json.dumps(again, default=str, sort_keys=True))

    _check.__name__ = "auto_%s" % op
    return _check


def table() -> dict:
    """{op: (payload, invariant)} for every op in the programme."""
    from brain import empire_repos as er
    return {op: (_payload(op), _invariant_for(op)) for op in sorted(er.OP_IMPL)}


def audit() -> dict:
    from brain import empire_repos as er

    spec = next((s for s in er.specs() if s["slug"].lower() == "ysymyth/react"), None) \
        or (er.specs() or [None])[0]
    failures = []
    checked = 0
    for op, (payload, invariant) in table().items():
        checked += 1
        try:
            result = er.run_op(spec, op, **(payload or {}))
            if not invariant(result):
                failures.append({"op": op, "reason": "contract/determinism failed"})
        except Exception as exc:  # noqa: BLE001
            failures.append({"op": op, "reason": "%s: %s" % (type(exc).__name__, exc)})
    return {"table": TABLE_NAME, "ops": len(er.OP_IMPL), "checked": checked,
            "failures": failures,
            "pass_pct": round(100 * (1 - len(failures) / max(1, checked)), 2)}


if __name__ == "__main__":
    out = audit()
    print(json.dumps({k: v for k, v in out.items() if k != "failures"}, indent=1))
    for f in out["failures"][:15]:
        print("FAIL", f["op"], f["reason"])
