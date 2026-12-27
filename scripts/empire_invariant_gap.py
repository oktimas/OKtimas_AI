"""List the empire ops that have no semantic invariant yet (value-checked proof).

The health gate counts invariants in `tests/test_empire_semantics.CHECKS`.  This
script prints which ops are missing one, grouped by their implementation module, so
the next batch of invariants can be written against a real list.

Run: python scripts/empire_invariant_gap.py
"""
from __future__ import annotations

import collections
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er  # noqa: E402


def main() -> int:
    sys.path.insert(0, str(ROOT / "tests"))
    covered = set()
    for module_name in ("tests.test_empire_semantics",
                        "tests.test_empire_semantics_batch"):
        try:
            module = __import__(module_name, fromlist=["CHECKS"])
            covered |= set(getattr(module, "CHECKS", {}))
        except Exception as exc:
            print("could not import %s: %s" % (module_name, exc))

    ops = set(er.OP_IMPL)
    missing = sorted(ops - covered)
    per_module = collections.defaultdict(list)
    for op in missing:
        path = er.OP_IMPL.get(op, "")
        per_module[path.split(":")[0] or "?"].append(op)

    print("ops total       : %d" % len(ops))
    print("with invariant  : %d" % len(ops & covered))
    print("missing         : %d" % len(missing))
    print("coverage        : %.1f%%" % (100 * len(ops & covered) / max(1, len(ops))))
    print()
    for module, items in sorted(per_module.items(), key=lambda kv: -len(kv[1])):
        print("%-22s %3d  %s" % (module, len(items), ", ".join(items[:10])))
    if len(missing) > 40:
        print("\n(all %d missing ops are listed above per module)" % len(missing))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())