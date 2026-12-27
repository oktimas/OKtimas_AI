# -*- coding: utf-8 -*-
"""Resolve the real licence for every NEW repo in Hassan's 1000-list.

Honesty rules
  * local evidence pehle: `brain/data/repo_cards.json` (kisi clone ya metadata
    pass ne asli LICENSE file parh li ho to wahi sach hai)
  * warna GitHub `raw.githubusercontent.com` se LICENSE file parhta hai
  * jo bhi resolve na ho wo `unverified` rehta hai — kabhi guess nahi

Output (resumable, atomic, one row per slug)
  brain/data/empire_lesson_1000_licenses.json

Usage
  python scripts/fetch_lesson_1000_licenses.py --limit 50
  python scripts/fetch_lesson_1000_licenses.py            # all pending
  python scripts/fetch_lesson_1000_licenses.py --report
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import user_batch_1000 as ub  # noqa: E402

OUT = os.path.join(ROOT, "brain", "data", "empire_lesson_1000_licenses.json")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")

LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst",
                 "COPYING", "COPYING.md", "COPYING.txt", "LICENCE",
                 "LICENSE-MIT", "LICENSE-APACHE", "LICENSE-APACHE-2.0")
MANIFEST_PROBE = ("pyproject.toml", "setup.py", "package.json", "pyproject.toml",
                  "Cargo.toml", "go.mod", "pom.xml", "composer.json")

_LOCK = threading.Lock()


def _classify(text: str) -> str:
    try:
        from brain.license_detect import classify
        return classify(text) or ""
    except Exception:  # noqa: BLE001
        return ""


def _get(url: str, timeout: int = 8) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read(30000).decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return ""
        return ""
    except Exception:  # noqa: BLE001
        return ""


def _card_license(cards: dict, slug: str):
    """Local evidence first — a clone/metadata pass already read the real file."""
    facts = cards.get(slug) or cards.get(slug.lower())
    if not isinstance(facts, dict):
        return None
    lic = facts.get("license") or {}
    spdx = str(lic.get("spdx") or "").strip()
    name = str(lic.get("file") or "").strip()
    if spdx and spdx not in ("unknown", "unrecognised", "no_license_file",
                             "unverified", "NOASSERTION"):
        where = "clone" if facts.get("present") else "metadata"
        return {"license": spdx, "verified": True,
                "detail": "%s (%s from %s)" % (spdx, where, name or "LICENSE"),
                "link_status": "ok" if facts.get("present") else "metadata-only",
                "source": "repo_cards:%s" % where}
    return None


def _network(slug: str):
    for branch in ("main", "master"):
        base = "https://raw.githubusercontent.com/%s/%s/" % (slug, branch)
        for name in LICENSE_NAMES:
            text = _get(base + name)
            if text and len(text) > 40:
                spdx = _classify(text)
                if spdx:
                    return {"license": spdx, "verified": True,
                            "detail": "%s (LICENSE fetched from %s)" % (spdx, branch),
                            "link_status": "ok", "source": "github:%s/%s" % (branch, name)}
                return {"license": "unverified", "verified": False,
                        "detail": "LICENSE file present but not recognised (%s)" % name,
                        "link_status": "ok", "source": "github:%s/%s" % (branch, name)}
        # no licence file: prove the repo exists before calling it missing
        for name in MANIFEST_PROBE:
            if _get(base + name):
                return {"license": "unverified", "verified": False,
                        "detail": "no licence file found; repo reachable (%s)" % name,
                        "link_status": "ok", "source": "github:%s/%s" % (branch, name)}
    return None


def load_out() -> dict:
    try:
        with open(OUT, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, list):
            return {str(r.get("slug", "")).lower(): r for r in data
                    if isinstance(r, dict)}
        if isinstance(data, dict):
            return {str(k).lower(): v for k, v in data.items()}
    except Exception:  # noqa: BLE001
        pass
    return {}


def save_out(rows: dict) -> None:
    ordered = [rows[k] for k in sorted(rows)]
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(ordered, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    have_license = load_out()

    if args.report:
        from collections import Counter
        c = Counter(str(v.get("license", "?")) for v in have_license.values())
        ver = sum(1 for v in have_license.values() if v.get("verified"))
        print("resolved rows: %d (verified %d)" % (len(have_license), ver))
        for k, n in c.most_common(25):
            print("  %-16s %d" % (k, n))
        return 0

    cards = {}
    try:
        with open(CARDS, encoding="utf-8") as fh:
            cards = json.load(fh)
        cards = {str(k).lower(): v for k, v in cards.items()}
    except Exception as exc:  # noqa: BLE001
        print("WARN cards unreadable: %s" % exc)

    targets = [r["slug"] for r in ub.repo_rows()
               if r["slug_lower"] not in have_license]
    if args.limit:
        targets = targets[:args.limit]
    print("pending: %d" % len(targets), flush=True)

    done = 0
    lock_holder = []

    def work(slug: str):
        key = slug.lower()
        rec = _card_license(cards, key)
        if rec is None:
            rec = _network(slug)
        if rec is None:
            rec = {"license": "unverified", "verified": False,
                   "detail": "unreachable from clone, cards and raw.githubusercontent",
                   "link_status": "missing", "source": "none"}
        rec["slug"] = slug
        rec["resolved_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with _LOCK:
            have_license[key] = rec
        return rec

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for i, rec in enumerate(pool.map(work, targets), 1):
            done += 1
            if i % 20 == 0 or i == len(targets):
                save_out(have_license)
                print("[%d/%d] %s -> %s" % (i, len(targets), rec["slug"],
                                            rec["license"]), flush=True)
    save_out(have_license)
    verified = sum(1 for v in have_license.values() if v.get("verified"))
    print("done: %d rows, %d verified, file %s" % (len(have_license), verified, OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
