"""Normalise generated integration modules so INFO["url"] is always GitHub-shaped.

Some earlier batches seeded `unverified` / `NOT-FOUND` rows with `"url": ""`.
`brain.empire_repos` and the agent registry expect a clickable GitHub URL; the
honest link state is already carried by `link_status` / `license_detail`.

This script only rewrites the embedded `SPEC` url field; it never touches code,
ops or capabilities.

    python scripts/fix_integration_urls.py --check
    python scripts/fix_integration_urls.py
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    changed = 0
    for path in sorted((ROOT / "brain").glob("empire_*_integration.py")):
        text = path.read_text(encoding="utf-8")
        if not re.search(r"['\"]url['\"]\s*:\s*(['\"])\1", text):
            continue
        match = re.search(r"['\"]slug['\"]\s*:\s*['\"]([^'\"]+)['\"]", text)
        if not match:
            continue
        url = "https://github.com/" + match.group(1)
        new = re.sub(r"['\"]url['\"]\s*:\s*(['\"])\1",
                     "'url': %r" % url, text, count=1)
        if new == text:
            continue
        changed += 1
        if not args.check:
            path.write_text(new, encoding="utf-8")
    print("integration modules with empty url: %d" % changed)
    return 1 if (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
