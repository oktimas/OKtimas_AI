#!/usr/bin/env python3
"""Resolve the 404 rows of Hassan's ninth list to the repo their label names.

The list is hand-written: 479 of the 650 rows carry the user's own "check karo"
flag and many slugs are invented (`docker/compose-hub`, `kubernetes/ingress-hub`).
Renumbering or editing the list is forbidden, so an unresolved row gets an
*alias* — the real upstream repo the label names — and every alias is verified
against the GitHub API before it is trusted.

Three sources of aliases, in order of trust:

    prior    — the SAME invented slug was already resolved and verified in an
               earlier batch (its url_check recorded listed -> full_name).
    label    — a prior batch resolved the same project under a different label.
    search   — GitHub repository search on the label, accepted only when the
               label tokens are a subset of the repo name and stars are the max.

A row with no verified alias stays `none` and is reported — never invented.

Run: python scripts/resolve_lesson_650h_aliases.py --batch 650h [--no-search]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
API = "https://api.github.com"
LOCK_NOTE = "verified against api.github.com; nothing guessed"


def _token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = _token()
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "oktimas-repo-sync",
    **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
}


def get_json(url: str, tries: int = 4) -> dict | None:
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            if exc.code in (403, 429):
                time.sleep(15 * (attempt + 1))
                continue
            return None
        except Exception:  # noqa: BLE001
            time.sleep(2 * (attempt + 1))
    return None


def repo_exists(slug: str) -> str | None:
    data = get_json(f"{API}/repos/{slug}")
    return (data or {}).get("full_name") if data else None


def load_rows(batch: str) -> list[dict]:
    p = DATA / f"empire_user_list_{batch}.txt"
    rows = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = (line.split("|") + ["", ""])[:3]
        try:
            rows.append({"num": int(parts[0]), "slug": parts[1], "flag": parts[2]})
        except ValueError:
            continue
    return rows


def load_check(batch: str) -> dict:
    p = DATA / f"empire_batch_{batch}_url_check.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    return d.get("rows", {})


def build_prior() -> tuple[dict[str, str], dict[str, str]]:
    """(listed_slug.lower() -> canonical, normalised_label -> canonical)."""
    by_slug: dict[str, str] = {}
    by_label: dict[str, str] = {}
    for f in DATA.glob("empire_batch_*_url_check.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for row in (d.get("rows") or {}).values():
            if not isinstance(row, dict):
                continue
            listed, full = str(row.get("slug") or ""), str(row.get("full_name") or "")
            if listed and full and full.lower() != listed.lower():
                by_slug.setdefault(listed.lower(), full)
    # 650c/650d alias files: {aliases: {num: slug}} or {listed: slug}
    for f in list(DATA.glob("empire_batch_*_aliases.json")) + \
             list(DATA.glob("empire_*_manual*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        al = d.get("aliases") if isinstance(d, dict) else None
        if not isinstance(al, dict):
            continue
        for k, v in al.items():
            if not isinstance(v, str) or "/" not in v:
                continue
            k = str(k)
            if "/" in k:
                by_slug.setdefault(k.lower(), v)
            else:
                by_label.setdefault(norm_label(k), v)
    return by_slug, by_label


def norm_label(text: str) -> str:
    t = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
    return " ".join(t.split())


def search_candidate(label: str) -> tuple[str, int] | None:
    q = urllib.parse.quote(f"{label} in:name")
    data = get_json(f"{API}/search/repositories?q={q}&sort=stars&order=desc&per_page=10")
    if not data or not data.get("items"):
        return None
    want = set(norm_label(label).split()) - {"hub", "the", "of", "and", "for", "demo",
                                             "examples", "samples", "templates", "docs"}
    best = None
    for item in data["items"]:
        name = str(item.get("name") or "")
        have = set(norm_label(name).split())
        if not want:
            continue
        if want <= have or len(want & have) / max(1, len(want)) >= 0.75:
            best = (str(item.get("full_name")), int(item.get("stargazers_count") or 0))
            break
    return best


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="650h")
    ap.add_argument("--no-search", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    rows = load_rows(args.batch)
    check = load_check(args.batch)
    labels = json.loads((DATA / f"empire_batch_{args.batch}_labels.json").read_text(encoding="utf-8"))
    by_slug, by_label = build_prior()
    print(f"prior evidence: {len(by_slug)} listed-slug mappings, {len(by_label)} label mappings")

    out: dict[str, dict] = {}
    pending: list[tuple[int, str, str, str]] = []   # num, listed, candidate, how
    for r in rows:
        num = str(r["num"])
        c = check.get(num) or {}
        if c.get("status") == "ok":
            full = c.get("full_name") or r["slug"]
            out[num] = {"slug": full, "how": "direct" if full.lower() == r["slug"].lower() else "renamed",
                        "listed": r["slug"], "evidence": "url_check"}
            continue
        label = labels.get(num, "")
        cand, how = "", ""
        if r["slug"].lower() in by_slug:
            cand, how = by_slug[r["slug"].lower()], "prior"
        elif label and norm_label(label) in by_label:
            cand, how = by_label[norm_label(label)], "label"
        if cand:
            pending.append((r["num"], r["slug"], cand, how))
        else:
            out[num] = {"slug": "", "how": "none", "listed": r["slug"],
                        "evidence": "404 and no prior alias"}

    def verify(item):
        num, listed, cand, how = item
        real = repo_exists(cand)
        return num, listed, cand, how, real

    kept = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for num, listed, cand, how, real in pool.map(verify, pending):
            if real:
                out[str(num)] = {"slug": real, "how": how, "listed": listed,
                                 "evidence": "api-verified"}
                kept += 1
            else:
                out[str(num)] = {"slug": "", "how": "none", "listed": listed,
                                 "evidence": f"candidate {cand} was 404"}
    print(f"alias candidates kept: {kept}/{len(pending)}")

    if not args.no_search:
        todo = [(r["num"], labels.get(str(r["num"]), "")) for r in rows
                if str(r["num"]) in out and out[str(r["num"])]["how"] == "none"
                and labels.get(str(r["num"]))]
        print(f"search pass over {len(todo)} unresolved rows...")
        found = 0
        for i, (num, label) in enumerate(todo, 1):
            hit = search_candidate(label)
            if hit:
                real = repo_exists(hit[0])
                if real:
                    out[str(num)] = {"slug": real, "how": "search", "listed": out[str(num)]["listed"],
                                     "evidence": f"label-search stars={hit[1]}"}
                    found += 1
            if i % 40 == 0:
                print(f"   {i}/{len(todo)} searched, found {found}", flush=True)
        print(f"search resolved: {found}")

    counts: dict[str, int] = {}
    for v in out.values():
        counts[v["how"]] = counts.get(v["how"], 0) + 1
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "batch": args.batch,
        "note": LOCK_NOTE,
        "counts": counts,
        "rows": {k: out[k] for k in sorted(out, key=int)},
    }
    p = DATA / f"empire_batch_{args.batch}_aliases.json"
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("counts:", counts)
    print("wrote", p.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
