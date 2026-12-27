"""Rebuild brain/wave_repos_truth.py from generated bridge modules on disk.

Recovery utility: if the wave module was overwritten, every generated
brain/<slug>_integration.py still carries its own metadata. This scans the
module files created for the truth wave, rebuilds the catalog + wave registry
and re-injects the TOOLS block into brain/tool_registry.py.

Usage: python -B scripts/rebuild_wave_truth.py [YYYY-MM-DD]
"""
from __future__ import annotations

import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
BRAIN = os.path.join(BASE, "brain")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

import build_repo_wave_truth as builder  # noqa: E402

META_RE = {
    "name": re.compile(r'"name": "([^"]*)"'),
    "repo": re.compile(r'"repo": "https://github\.com/([^"]*)"'),
    "license": re.compile(r'"license": "([^"]*)"'),
}
ENV_RE = re.compile(r"_ENV_REQUIRED = \('([^']+)'",)


def main() -> int:
    day = sys.argv[1] if len(sys.argv) > 1 else "2026-12-08"
    cut = time.mktime(time.strptime(day + " 00:00", "%Y-%m-%d %H:%M"))
    rows = []
    for fn in sorted(os.listdir(BRAIN)):
        if not fn.endswith("_integration.py"):
            continue
        path = os.path.join(BRAIN, fn)
        if os.path.getmtime(path) < cut:
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        name = (META_RE["name"].search(text) or [None, ""])[1] if META_RE["name"].search(text) else ""
        repo = (META_RE["repo"].search(text) or [None, ""])[1] if META_RE["repo"].search(text) else ""
        lic = (META_RE["license"].search(text) or [None, "unverified"])[1] if META_RE["license"].search(text) else "unverified"
        envm = ENV_RE.search(text)
        env = envm.group(1) if envm else ""
        slug = fn[: -len("_integration.py")]
        desc = "%s (%s) — optional service/CLI adapter bridge with OKTIMAS memory." % (name or slug, lic)
        rows.append((len(rows) + 1, name or slug, slug, repo, lic, "", "", env, desc, "api"))
    print("reconstructed rows: %d" % len(rows))
    if not rows:
        return 1
    builder.write_catalog(rows)
    with open(builder.WAVE_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(builder.build_wave_module(rows))
    builder.update_registry()
    print("rewrote: %s" % os.path.relpath(builder.WAVE_FILE, BASE))
    print("rewrote: %s" % os.path.relpath(builder.CATALOG_FILE, BASE))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
