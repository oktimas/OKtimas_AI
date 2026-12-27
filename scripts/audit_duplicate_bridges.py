"""Find duplicate bridges: my batch repos that some OTHER module already integrates.

The user's rule was explicit: "avoid duplicated code — if OKTIMAS already has similar
functionality, reuse or extend it".  This script scans the whole package for every
GitHub URL of the batch and reports any file that is not one of the batch's own
`brain/empire_<slug>_integration.py` modules.  Anything reported is a duplicate that
must be removed or merged.

Run: python scripts/audit_duplicate_bridges.py [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import batch_221_860_specs as curated  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import user_batch_221_860 as ub  # noqa: E402


def _dead_modules() -> set:
    """Module paths listed as unreachable dead code in docs/DEAD_CODE.md.

    A dead file is NOT a bridge: mentioning a repo URL there proves nothing is
    integrated.  Without this filter the audit reported e.g.
    `tools/wave93_registry.py` as an existing bridge for castorini/pyserini and
    a real, working ops module was deleted as a "duplicate".
    """
    dead: set = set()
    try:
        text = (ROOT / "docs" / "DEAD_CODE.md").read_text(encoding="utf-8",
                                                          errors="replace")
    except Exception:
        return dead
    for raw in re.findall(r"`([A-Za-z_][\w.]*)`", text):
        dead.add(raw)
        dead.add(raw.replace(".", "/"))
    return dead


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    # slug -> the batch row that owns it.  Only rows that are REALLY seeded count:
    # slugs handled by an earlier wave are excluded on purpose (reuse, no duplicate).
    owned = {}
    for num in sorted(curated.BATCH_SPECS):
        row = next((r for r in ub.rows() if r["num"] == num), None)
        if row:
            owned[row["slug_lower"]] = {"num": num, "slug": row["slug"]}
    for slug in curated.LEGACY_EXTENSION_SPECS:
        owned.setdefault(slug.lower(), {"num": None, "slug": slug})

    seeded = {spec["slug"].lower() for spec in er.specs() if spec.get("num", 0) > 550}
    owned = {slug: info for slug, info in owned.items() if slug in seeded}

    my_modules = {("brain", "empire_%s_integration.py" % er.slug_of({"slug": info["slug"]}))
                  for info in owned.values()}

    # every python file that mentions a batch repo URL
    mentions: dict = defaultdict(list)
    pattern = re.compile(r"github\.com/([A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+)", re.I)
    dead = _dead_modules()
    for path in list(ROOT.glob("brain/*.py")) + list(ROOT.glob("tools/*.py")) + \
            list(ROOT.glob("*.py")):
        mod = "%s.%s" % (path.parent.name, path.stem) if path.parent != ROOT else path.stem
        if mod in dead or path.stem in dead:
            continue          # dead code is not a bridge
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        if "github.com/" not in text:
            continue
        for match in pattern.finditer(text):
            slug = match.group(1).lower().rstrip("/").removesuffix(".git")
            if slug in owned:
                own_file = "empire_%s_integration.py" % er.slug_of({"slug": owned[slug]["slug"]})
                if path.name == own_file:
                    continue          # the batch's own module is not a duplicate
                mentions[slug].append("%s/%s" % (path.parent.name, path.name))

    duplicates = {slug: sorted(set(files)) for slug, files in mentions.items() if files}
    report = {
        "batch_slugs": len(owned),
        "duplicate_slugs": len(duplicates),
        "duplicates": [
            {"slug": slug, "user_num": owned[slug]["num"], "also_in": files}
            for slug, files in sorted(duplicates.items())
        ],
    }
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print("batch slugs: %d | duplicates: %d" % (report["batch_slugs"],
                                                    report["duplicate_slugs"]))
        for row in report["duplicates"]:
            print("  #%s %-42s -> %s" % (row["user_num"], row["slug"],
                                         ", ".join(row["also_in"][:3])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())