# -*- coding: utf-8 -*-
"""Wave-2 (list 500d20): verify + metadata + licence fetch from GitHub.

Source: data/galaxy_w2/urls.txt (Hassan's pasted 500 links, exact order).
Creates:
  brain/data/empire_user_list_500d20.txt     (num|owner/repo, resolved)
  brain/data/empire_lesson_500d20_resolution.json   (per-row evidence + metadata)
  brain/data/empire_lesson_500d20_licenses.json     (licence truth, honest)

Policy: never guess. 404 -> name search, accept only real name match -> mapped.
Licence: GitHub SPDX -> raw LICENSE classify -> else unverified/NOASSERTION.

Usage:
  python scripts/w2_fetch_500d20.py [--limit N] [--threads 6]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RAW = ROOT / "data" / "galaxy_w2" / "urls.txt"
LIST = ROOT / "brain" / "data" / "empire_user_list_500d20.txt"
RES = ROOT / "brain" / "data" / "empire_lesson_500d20_resolution.json"
LIC = ROOT / "brain" / "data" / "empire_lesson_500d20_licenses.json"
UA = {"User-Agent": "oktimas-w2-verify", "Accept": "application/vnd.github+json"}
LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst", "COPYING",
                 "COPYING.md", "license", "License")


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return os.environ.get("GITHUB_TOKEN", "")


TOKEN = _token()
HEAD = dict(UA)
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN

_LOCK = threading.Lock()


def _get(url: str, timeout: int = 25):
    req = urllib.request.Request(url, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace")), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, {}, dict(exc.headers or {})
    except Exception:
        return 0, {}, {}


def _get_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA["User-Agent"]})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read(200000).decode("utf-8", "replace")
    except Exception:
        return ""


def classify(text: str) -> tuple[str, str]:
    t = (text or "").lower()
    if not t.strip():
        return "unverified", ""
    if "gnu affero general public license" in t:
        return ("AGPL-3.0", "GNU Affero GPL v3") if "version 3" in t else ("AGPL", "GNU Affero GPL")
    if "gnu lesser general public license" in t:
        return ("LGPL-3.0", "GNU Lesser GPL v3") if "version 3" in t else ("LGPL-2.1", "GNU Lesser GPL")
    if "gnu general public license" in t:
        return ("GPL-3.0", "GNU GPL v3") if "version 3" in t else ("GPL-2.0", "GNU GPL v2")
    if "apache license" in t and "2.0" in t:
        return "Apache-2.0", "Apache License 2.0"
    if "mozilla public license" in t and "2.0" in t:
        return "MPL-2.0", "Mozilla Public License 2.0"
    if "mit license" in t or re.search(r"permission is hereby granted, free of charge", t):
        return "MIT", "MIT License"
    if "bsd 3-clause" in t or ("redistribution and use in source and binary forms" in t and "neither the name" in t):
        return "BSD-3-Clause", "BSD 3-Clause"
    if "bsd 2-clause" in t or "redistribution and use in source and binary forms" in t:
        return "BSD-2-Clause", "BSD 2-Clause"
    if "creative commons attribution-sharealike 4.0" in t:
        return "CC-BY-SA-4.0", "Creative Commons BY-SA 4.0"
    if "creative commons attribution 4.0" in t:
        return "CC-BY-4.0", "Creative Commons BY 4.0"
    if "cc0 1.0" in t or "creative commons zero" in t:
        return "CC0-1.0", "Creative Commons Zero 1.0"
    if "unlicense" in t:
        return "Unlicense", "The Unlicense"
    if "boost software license" in t:
        return "BSL-1.0", "Boost Software License 1.0"
    if "eclipse public license" in t:
        return "EPL-2.0", "Eclipse Public License"
    return "NOASSERTION", text.strip().splitlines()[0][:120]


def _search(name: str) -> str:
    url = ("https://api.github.com/search/repositories?q="
           + urllib.parse.quote('"%s" in:name' % name) + "&sort=stars&order=desc&per_page=10")
    status, data, _h = _get(url)
    if status != 200:
        return ""
    want = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    for item in data.get("items") or []:
        full = str(item.get("full_name") or "")
        cand = re.sub(r"[^a-z0-9]+", "-", full.split("/")[-1].lower()).strip("-")
        if want and (cand == want or cand.startswith(want + "-") or cand.endswith("-" + want)
                     or want in cand):
            return full
    return ""


def _license_from_meta(slug: str, meta: dict) -> dict:
    lic = meta.get("license") or {}
    spdx = str(lic.get("spdx_id") or "")
    name = str(lic.get("name") or "")
    if spdx and spdx != "NOASSERTION":
        return {"license": spdx, "verified": True, "detail": name or spdx,
                "link_status": "archived" if meta.get("archived") else "ok"}
    branch = str(meta.get("default_branch") or "HEAD")
    for fname in LICENSE_FILES:
        text = _get_text("https://raw.githubusercontent.com/%s/%s/%s" % (slug, branch, fname))
        if text.strip():
            found, detail = classify(text)
            return {"license": found, "verified": found not in ("NOASSERTION", "unverified"),
                    "detail": detail or ("raw " + fname), "link_status": "ok"}
    if spdx == "NOASSERTION":
        return {"license": "NOASSERTION", "verified": False,
                "detail": "GitHub reports a licence it cannot identify; no LICENSE file read",
                "link_status": "archived" if meta.get("archived") else "ok"}
    return {"license": "unverified", "verified": False,
            "detail": "no licence metadata and no LICENSE file",
            "link_status": "archived" if meta.get("archived") else "unknown"}


def fetch_one(row: dict) -> dict:
    num, given = row["num"], row["slug"]
    slug = given
    status, meta, _h = _get("https://api.github.com/repos/" + slug)
    link = "verified"
    if status == 404:
        found = _search(given.split("/")[-1])
        time.sleep(0.4)
        if found and found.lower() != given.lower():
            slug, link = found, "mapped"
            status, meta, _h = _get("https://api.github.com/repos/" + slug)
    if status != 200:
        return {"num": num, "given": given, "resolved": "", "status": "missing",
                "http": status, "license": "unverified", "verified": False,
                "detail": "repo not found on GitHub (HTTP %s)" % status,
                "link_status": "missing", "meta": {},
                "resolved_slug": slug if status not in (404, 0) else ""}
    lic = _license_from_meta(slug, meta if isinstance(meta, dict) else {})
    out = {
        "num": num, "given": given, "resolved": str(meta.get("full_name") or slug),
        "status": link, "http": 200,
        "meta": {
            "full_name": meta.get("full_name"), "description": meta.get("description") or "",
            "topics": meta.get("topics") or [], "stars": int(meta.get("stargazers_count") or 0),
            "forks": int(meta.get("forks_count") or 0), "language": meta.get("language") or "",
            "default_branch": meta.get("default_branch") or "",
            "size_kb": int(meta.get("size") or 0), "archived": bool(meta.get("archived")),
            "fork": bool(meta.get("fork")), "pushed_at": meta.get("pushed_at") or "",
            "created_at": meta.get("created_at") or "", "homepage": meta.get("homepage") or "",
            "html_url": meta.get("html_url") or ("https://github.com/" + slug),
            "has_issues": bool(meta.get("has_issues")), "open_issues": int(meta.get("open_issues_count") or 0),
        },
        "license": lic["license"], "verified": lic["verified"], "detail": lic["detail"],
        "link_status": lic["link_status"],
    }
    return out


def load_rows() -> list[dict]:
    urls = [l.strip() for l in RAW.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = []
    for i, u in enumerate(urls, 1):
        m = re.match(r"https?://github\.com/([^/]+)/([^/\s]+?)(?:\.git)?/?$", u.strip())
        slug = (m.group(1) + "/" + m.group(2)) if m else "-"
        rows.append({"num": i, "slug": slug, "flag": "" if m else "x"})
    return rows


def write_list(rows: list[dict], resolution: dict[str, dict]) -> None:
    lines = ["# Hassan's list (500 rows, pasted 2026-12-19, resent same day). Batch id: 500d20.",
             "# Exact order, never renumbered; format: num|owner/repo|flag (flag x = no verifiable repo)",
             "# Source: data/galaxy_w2/urls.txt (raw, untouched)."]
    for r in rows:
        ev = resolution.get(str(r["num"]), {})
        if ev.get("status") in ("verified", "mapped") and ev.get("resolved"):
            lines.append("%d|%s" % (r["num"], ev["resolved"]))
        elif ev.get("status") == "missing" or r.get("slug") == "-":
            lines.append("%d|-|x" % r["num"])
        else:
            lines.append("%d|%s" % (r["num"], r["slug"]))
    tmp = LIST.with_suffix(".tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp, LIST)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rows = load_rows()
    if len(rows) != 500:
        print("WARN list rows =", len(rows))
    if not LIST.exists():
        write_list(rows, {})
    cache: dict[str, dict] = {}
    if RES.exists():
        try:
            for r in json.loads(RES.read_text(encoding="utf-8")):
                cache[str(r.get("num"))] = r
        except Exception:
            cache = {}
    todo = [r for r in rows if str(r["num"]) not in cache or cache[str(r["num"])].get("status") == "missing"
            or cache[str(r["num"])].get("http") in (0, 403, 429)]
    # missing rows already resolved by search should not be retried endlessly unless --limit
    todo = [r for r in todo if r.get("slug") != "-"]
    if args.limit:
        todo = todo[: args.limit]
    print("rows=%d cached=%d todo=%d token=%s" % (len(rows), len(cache), len(todo), "yes" if TOKEN else "no"),
          flush=True)
    if not TOKEN:
        print("WARNING: no GITHUB_TOKEN — unauth limit 60/hr, will stop on 403", flush=True)

    done = 0
    rate_hit = False

    def work(row):
        return fetch_one(row)

    if todo:
        with cf.ThreadPoolExecutor(max_workers=max(1, args.threads)) as pool:
            futs = {pool.submit(work, r): r for r in todo}
            for fut in cf.as_completed(futs):
                row = futs[fut]
                try:
                    rec = fut.result()
                except Exception as exc:
                    rec = {"num": row["num"], "given": row["slug"], "resolved": "",
                           "status": "missing", "http": 0, "license": "unverified",
                           "verified": False, "detail": "fetch error %s" % type(exc).__name__,
                           "link_status": "unknown", "meta": {}}
                with _LOCK:
                    cache[str(row["num"])] = rec
                    done += 1
                    if rec.get("http") in (403, 429):
                        rate_hit = True
                    if done % 10 == 0:
                        items = [cache[k] for k in sorted(cache, key=lambda x: int(x))]
                        tmp = RES.with_suffix(".tmp")
                        tmp.write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
                        os.replace(tmp, RES)
                        print("  %d/%d (rate_hit=%s)" % (done, len(todo), rate_hit), flush=True)
                if rate_hit:
                    # let in-flight finish; no new sleeps needed
                    pass
    items = [cache[k] for k in sorted(cache, key=lambda x: int(x))]
    tmp = RES.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, RES)

    # licences file (all resolved rows)
    lic_rows = []
    for rec in items:
        if rec.get("status") in ("verified", "mapped") and rec.get("resolved"):
            lic_rows.append({
                "slug": rec["resolved"], "num": rec["num"], "license": rec.get("license", "unverified"),
                "verified": bool(rec.get("verified")), "detail": rec.get("detail", ""),
                "link_status": rec.get("link_status", "ok"),
            })
    tmp = LIC.with_suffix(".tmp")
    tmp.write_text(json.dumps(lic_rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LIC)

    resolution = {str(r["num"]): r for r in items}
    if not args.limit:
        write_list(rows, resolution)

    counts: dict = {}
    for r in items:
        counts[r.get("status")] = counts.get(r.get("status"), 0) + 1
    lic_counts: dict = {}
    for r in items:
        k = r.get("license", "?")
        lic_counts[k] = lic_counts.get(k, 0) + 1
    print("resolution:", json.dumps(counts, ensure_ascii=False))
    print("licences:", json.dumps(dict(sorted(lic_counts.items(), key=lambda kv: -kv[1])[:15]), ensure_ascii=False))
    print("missing:", [(r["num"], r.get("given")) for r in items if r.get("status") == "missing"][:40])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
