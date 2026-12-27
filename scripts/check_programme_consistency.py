"""Report programme drift between canon, manifest and generated modules.

Several sessions share this workspace, so the manifest can be mid-write while
another list is being seeded.  Batch tests therefore assert only their own rows;
this script is the global audit to run when the workspace is idle:

  * anchor prefix matches `programme_canon_550`
  * every canonical slug is seeded
  * every canonical slug has a generated module
  * manifest numbers are unique and cover 1..N
  * manifest order matches canonical order

Exit code 0 = consistent, 1 = drift found (details printed).

    python scripts/check_programme_consistency.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from brain import empire_repos as er
    from brain import programme_canon as canon
    from brain.programme_canon_550 import SLUGS as ANCHOR

    rows = er.specs()
    slugs = canon.canonical_slugs()
    try:  # 171 stale slugs (58 old-owner aliases + 113 dead 404) are never seeded
        from brain.programme_canon_aliases import filter_canon
        slugs = filter_canon(slugs)
    except Exception:
        pass
    seeded = [str(r.get("slug", "")).lower() for r in rows]
    seeded_set = set(seeded)
    problems = []

    if seeded[:550] != [s.lower() for s in ANCHOR]:
        problems.append("anchor prefix differs from programme_canon_550")

    missing = [s for s in slugs if s.lower() not in seeded_set]
    if missing:
        problems.append("%d canonical slugs not seeded (e.g. %s)" % (len(missing), missing[:5]))

    extra = [s for s in seeded_set if s not in {x.lower() for x in slugs}]
    if extra:
        problems.append("%d seeded slugs not in canon (e.g. %s)" % (len(extra), extra[:5]))

    modules = set()
    for base in (ROOT / "brain", ROOT):
        for path in base.glob("empire_*_integration.py"):
            modules.add(path.name[len("empire_"):-len("_integration.py")])
    try:  # template adapters are synthesized by brain.empire_factory since 2026-12-19
        from brain import empire_factory as _ef
        modules |= set(_ef.build_spec_map())
    except Exception:
        pass
    no_module = [s for s in slugs if er.slug_of({"slug": s}) not in modules]
    if no_module:
        problems.append("%d canonical slugs without a module (e.g. %s)" % (len(no_module), no_module[:5]))

    nums = [int(r.get("num", 0)) for r in rows]
    if len(nums) != len(set(nums)):
        problems.append("duplicate manifest numbers")
    if nums and (min(nums) != 1 or max(nums) != len(nums)):
        problems.append("manifest numbers do not cover 1..%d" % len(rows))

    if seeded != [s.lower() for s in slugs]:
        problems.append("manifest order differs from canonical order "
                        "(run scripts/reorder_specs_to_canon.py when idle)")

    print("canon %d · manifest %d · modules %d" % (len(slugs), len(rows), len(modules)))
    if problems:
        print("DRIFT:")
        for item in problems:
            print("  - " + item)
        return 1
    print("CONSISTENT")
    return 0


if __name__ == "__main__":
    sys.exit(main())
