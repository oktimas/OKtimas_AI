"""Consolidated invariant audit across every semantic table.

The programme grew fast, so value-level invariants live in more than one table
(`tests.test_empire_semantics` and `tests.test_empire_semantics_batch`). This
script runs *every* invariant from *every* table against the live ops, reports
per-table and overlap statistics, and writes `docs/EMPIRE_INVARIANTS.json`.

It never edits those tables and never raises: a broken table is reported, not
crashed on.

Run: python scripts/empire_invariants.py [--quiet] [--strict]
     --strict  exit non-zero when any invariant fails or an op has no invariant
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# `empire_auto_invariants` and `audit_empire_ops` live in scripts/, and this file
# is run as `python scripts/empire_invariants.py` — without this line the auto
# table silently failed to import and invariant coverage stalled at the
# hand-written 358 ops (measured 2026-12-19).
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "docs" / "EMPIRE_INVARIANTS.json"

TABLES = (
    "tests.test_empire_semantics",
    "tests.test_empire_semantics_batch",
    "tests.test_empire_semantics_547",
    "tests.test_empire_semantics_905",
    "tests.test_empire_semantics_650c",
    "tests.test_empire_semantics_920",
)


AUTO_TABLE = "auto_contract"


def load_tables() -> dict:
    """Return {table_name: {op: (payload, invariant)}} for every importable table.

    Hand-written semantic tables come first; `empire_auto_invariants` then fills
    every op that no hand table covers with a contract+determinism invariant, so
    coverage can never silently fall behind waves that add new ops.
    """
    tables = {}
    for name in TABLES:
        try:
            module = __import__(name, fromlist=["CHECKS"])
            checks = getattr(module, "CHECKS", {})
            if isinstance(checks, dict) and checks:
                tables[name] = checks
        except Exception as exc:  # noqa: BLE001
            tables[name] = {"__error__": ({"error": "%s: %s" % (type(exc).__name__, exc)}, None)}
    try:
        import empire_auto_invariants as auto
        tables[AUTO_TABLE] = auto.table()
    except Exception as exc:  # noqa: BLE001
        tables[AUTO_TABLE] = {"__error__": ({"error": "%s: %s" % (type(exc).__name__, exc)}, None)}
    return tables


def audit() -> dict:
    from brain import empire_repos as er
    all_specs = er.specs() or []
    spec = next((s for s in all_specs if s["slug"].lower() == "ysymyth/react"), None)
    if spec is None:
        spec = all_specs[0] if all_specs else None

    def specs_for(op: str, limit: int = 12) -> list:
        """Every op is implemented per domain, so a value-level invariant only
        has to hold for the spec whose domain actually implements it."""
        out = []
        for s in all_specs:
            try:
                if op in er.ops_of(s):
                    out.append(s)
            except Exception:  # noqa: BLE001
                continue
            if len(out) >= limit:
                break
        return out or ([spec] if spec is not None else [])

    ops = set(er.OP_IMPL)
    tables = load_tables()
    per_table, failures = {}, []
    payloads = {}
    for name, checks in tables.items():
        clean = {op: entry for op, entry in checks.items()
                 if op != "__error__" and isinstance(entry, tuple) and len(entry) == 2}
        per_table[name] = {"entries": len(clean), "ops": sorted(clean)[:200]}
        for op, (payload, invariant) in sorted(clean.items()):
            payloads.setdefault(op, []).append((name, payload, invariant))
    for op in sorted(payloads):
        if op not in er.OP_IMPL:
            failures.append({"op": op, "table": "unknown", "reason": "op not in programme"})
            continue
        if spec is None:
            continue
        candidates = []
        if spec is not None:
            candidates.append(spec)
        candidates += [s for s in specs_for(op) if s is not spec]
        for name, payload, invariant in payloads[op]:
            if not callable(invariant):
                failures.append({"op": op, "table": name, "reason": "invariant not callable"})
                continue
            passed, notes = False, []
            # 1) exact previous behaviour: evaluate on the reference spec
            try:
                ref_result = er.run_op(spec, op, **(payload or {}))
            except Exception as exc:  # noqa: BLE001
                ref_result = None
                notes.append("reference %s: %s" % (type(exc).__name__, exc))
            if ref_result is not None:
                try:
                    passed = bool(invariant(ref_result))
                except Exception as exc:  # noqa: BLE001
                    notes.append("reference %s: %s" % (type(exc).__name__, exc))
                if not passed:
                    notes.append("reference: invariant false")
            # 2) the same op may be implemented per domain — accept any spec that
            #    satisfies the relation, so cross-domain differences are not
            #    reported as regressions.
            if not passed:
                for s in candidates:
                    if s is spec:
                        continue
                    try:
                        result = er.run_op(s, op, **(payload or {}))
                    except Exception as exc:  # noqa: BLE001
                        notes.append("%s: %s: %s" % (s["slug"], type(exc).__name__, exc))
                        continue
                    try:
                        if invariant(result):
                            passed = True
                            break
                    except Exception as exc:  # noqa: BLE001
                        notes.append("%s: %s: %s" % (s["slug"], type(exc).__name__, exc))
            if not passed:
                failures.append({"op": op, "table": name,
                                 "reason": "no implementing spec satisfies the invariant",
                                 "detail": notes[:6]})
    covered = set(payloads) & ops
    overlap = sorted(op for op in payloads if len(payloads[op]) > 1)
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ops": len(ops),
        "ops_with_invariant": len(covered),
        "ops_without_invariant": sorted(ops - covered),
        "tables": {name: {"entries": info["entries"]} for name, info in per_table.items()},
        "overlap_ops": len(overlap),
        "overlap_sample": overlap[:20],
        "invariants_run": sum(len(v) for v in payloads.values()),
        "failures": failures,
        "pass_pct": round(100 * (1 - len(failures) / max(1, sum(len(v) for v in payloads.values()))), 2),
    }


def cross_check() -> dict:
    """Feed each table's payload to the other table's invariant (contradiction hunt).

    An invariant that only holds for its own payload is *payload-specific*; one
    that holds on both is *structural*. Contradictions (one table expects A, the
    other expects not-A on the same input) surface here instead of in production.
    """
    from brain import empire_repos as er
    spec = next((s for s in er.specs() if s["slug"].lower() == "ysymyth/react"), None)
    if spec is None:
        return {"ok": False, "error": "no spec"}
    tables = load_tables()
    entries: dict[str, list] = {}
    for name, checks in tables.items():
        for op, entry in checks.items():
            if op == "__error__" or not (isinstance(entry, tuple) and len(entry) == 2):
                continue
            entries.setdefault(op, []).append((name, entry[0] or {}, entry[1]))
    structural, payload_specific, exact_value, errors = [], [], [], []
    for op, variants in sorted(entries.items()):
        if len(variants) < 2 or op not in er.OP_IMPL:
            continue
        for i, (name_a, payload_a, inv_a) in enumerate(variants):
            for name_b, payload_b, inv_b in variants[i + 1:]:
                if payload_a == payload_b:
                    continue
                try:
                    res_a = er.run_op(spec, op, **payload_a)
                    res_b = er.run_op(spec, op, **payload_b)
                except Exception as exc:  # noqa: BLE001
                    errors.append({"op": op, "error": str(exc)[:120]})
                    continue
                if not res_a.get("ok") or not res_b.get("ok"):
                    continue
                a_on_b = _safe(inv_a, res_b)
                b_on_a = _safe(inv_b, res_a)
                if a_on_b and b_on_a:
                    structural.append(op)
                elif not a_on_b and not b_on_a:
                    # both invariants assert exact values for their own payload —
                    # expected for value-level checks, reported for visibility
                    exact_value.append({"op": op, "tables": [name_a, name_b]})
                else:
                    payload_specific.append({"op": op, "only_own_payload": name_a if a_on_b else name_b})
    return {"ok": True,
            "overlap_pairs_checked": len(structural) + len(payload_specific) + len(exact_value),
            "structural": sorted(set(structural)), "payload_specific": payload_specific[:40],
            "exact_value_pairs": len(exact_value), "errors": errors[:10]}


def _safe(invariant, result) -> bool:
    try:
        return bool(invariant(result))
    except Exception:  # noqa: BLE001
        return False


def _short(result) -> str:
    try:
        return json.dumps(result, default=str)[:200]
    except Exception:
        return str(result)[:200]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--cross", action="store_true", help="also cross-check overlapping tables")
    args = ap.parse_args()
    data = audit()
    if args.cross:
        data["cross_check"] = cross_check()
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    if not args.quiet:
        print("ops=%d with-invariant=%d invariants-run=%d overlap=%d failures=%d" % (
            data["ops"], data["ops_with_invariant"], data["invariants_run"],
            data["overlap_ops"], len(data["failures"])))
        for f in data["failures"][:10]:
            print("  FAIL %-22s %-40s %s" % (f["op"], f["table"], f["reason"]))
        if data["ops_without_invariant"]:
            print("  no invariant:", ", ".join(data["ops_without_invariant"][:10]))
        cross = data.get("cross_check") or {}
        if cross.get("ok"):
            print("  cross-check: pairs=%d structural=%d exact-value=%d" % (
                cross["overlap_pairs_checked"], len(cross["structural"]),
                cross.get("exact_value_pairs", 0)))
    if args.strict and (data["failures"] or data["ops_without_invariant"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
