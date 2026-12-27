"""One-off probe for the 4 failing empire invariants (audit 2026-12-19)."""
import json
import sys

sys.path.insert(0, ".")

from brain import empire_repos as er

CASES = {
    "build_matrix": {"compilers": ["gcc", "clang"], "mpi": ["openmpi", "mpich"], "oses": ["linux"]},
    "event_budget": {"events": 1000, "threads": 8, "event_bytes": 64, "seconds": 60},
    "query_cost": {},
    "timestep_check": {},
}

for op, kw in CASES.items():
    specs = [s for s in er.specs() if op in er.ops_of(s)]
    print("==", op, "| specs:", len(specs))
    if not specs:
        continue
    s = specs[0]
    print("   slug:", s["slug"], "| domain:", s.get("domain"))
    try:
        r = er.run_op(s, op, **kw)
        print("   result:", json.dumps(r, default=str)[:500])
    except Exception as exc:  # noqa: BLE001
        print("   EXC:", type(exc).__name__, str(exc)[:300])
