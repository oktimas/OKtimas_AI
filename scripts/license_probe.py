# -*- coding: utf-8 -*-
"""Probe the real licence of one or more GitHub repos (no API key, no guessing).

raw.githubusercontent.com se LICENSE file padhta hai aur `brain/license_detect.py`
se classify karta hai (title-first). Har repo ke liye evidence bhi deta hai, taake
report me "verified" likhne ka proof ho.

Usage:
  python scripts/license_probe.py owner/repo [owner/repo ...]
  python scripts/license_probe.py --file docs/repo_queue_parts/batch14_list_2026-12-07.txt
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain.license_detect import classify, evidence  # noqa: E402

FILES = ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "LICENSE.rst",
         "COPYING.md", "LICENCE", "LICENSE-MIT", "LICENSE-APACHE"]
BRANCHES = ["main", "master"]


def get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read(14000).decode("utf-8", "replace")
    except urllib.error.HTTPError:
        return None
    except Exception:
        return None


def probe(slug):
    slug = slug.strip().strip("/")
    for branch in BRANCHES:
        for name in FILES:
            text = get("https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, name))
            if text and len(text) > 60:
                spdx = classify(text)
                if spdx:
                    return {"repo": slug, "license": spdx, "file": name + "@" + branch,
                            "evidence": evidence(text)}
    return {"repo": slug, "license": "", "file": "", "evidence": ""}


def rows_from_file(path):
    rx = re.compile(r"^(\d+)\.\s+(.+?):\s*(https://github\.com/[\w\-\.]+/[\w\-\.]+)")
    out = []
    for line in open(path, encoding="utf-8"):
        m = rx.match(line.strip())
        if m:
            out.append((int(m.group(1)), m.group(3).split("github.com/", 1)[1].rstrip("/")))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    numbered = []
    if "--file" in sys.argv:
        path = args[0]
        numbered = rows_from_file(path)
        targets = [s for _n, s in numbered]
    else:
        targets = args
    out = []
    for slug in targets:
        rec = probe(slug)
        out.append(rec)
        print("%-46s %-14s %s" % (rec["repo"], rec["license"] or "UNKNOWN",
                                  (rec["evidence"] or "")[:60]))
    if "--json" in sys.argv:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
