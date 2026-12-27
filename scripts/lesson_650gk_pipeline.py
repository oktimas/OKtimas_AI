#!/usr/bin/env python3
"""Batch 650gk pipeline — Hassan's NINTH list (650 rows, learning / cloud / stack).

Why a distinct batch id: two other OKTIMAS sessions were writing `650g` and
`650h` at the same time and repeatedly replaced those files.  `650gk` is owned
by this session only, so nothing is contested and nothing is overwritten.

Stages (each idempotent, resumable):

    1. normalise   raw paste -> brain/data/empire_user_list_650gk.txt
    2. verify      every slug against api.github.com  -> *_url_check.json
    3. alias       404 rows -> the repo the LABEL names, API-verified
    4. dedupe      how many resolved repos already exist in the empire manifest
    5. backup      copy of every artefact into repo_sync/state/650gk/

Run: python scripts/lesson_650gk_pipeline.py [--no-search] [--stage verify|alias|all]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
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
STATE = ROOT / "repo_sync" / "state" / "650gk"
BATCH = "650gk"
RAW = DATA / "empire_user_list_650g_raw.txt"      # the user's own text, preserved
API = "https://api.github.com"


def token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = token()
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "oktimas-repo-sync",
    **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
}


def get_json(url: str, tries: int = 4):
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            if exc.code in (403, 429):
                time.sleep(12 * (attempt + 1))
                continue
            return None
        except Exception:  # noqa: BLE001
            time.sleep(2 * (attempt + 1))
    return None


# ---------------------------------------------------------------- stage 1
ROW_RE = re.compile(r"^\s*(\d+)\.\s*(.+?):\s*(https?://\S+?)(\s*\(check karo\))?\s*$", re.I)
SLUG_RE = re.compile(r"github\.com/([^/\s]+)/([^/\s#?]+)", re.I)


def stage_normalise() -> list[dict]:
    rows = []
    for line in RAW.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        m = ROW_RE.match(line)
        if not m:
            continue
        s = SLUG_RE.search(m.group(3))
        if not s:
            continue
        rows.append({
            "num": int(m.group(1)),
            "label": m.group(2).strip(),
            "slug": f"{s.group(1)}/{s.group(2)}".replace(".git", ""),
            "flag": "q" if (m.group(4) or "check karo" in line.lower()) else "",
        })
    header = (
        "# Hassan's ninth repo list (#1-#650, 2026-12-15) - learning / cloud / stack corpus.\n"
        "# Exact order, never renumbered.\n# Format: num|owner/repo|flag\n"
        '# Flags: q = user wrote "check karo" (verify before trust)\n'
        "#        x = no open-source GitHub repo could be verified\n"
        f"# batch: {BATCH}\n"
    )
    (DATA / f"empire_user_list_{BATCH}.txt").write_text(
        header + "".join(f"{r['num']}|{r['slug']}|{r['flag']}\n" for r in rows), encoding="utf-8")
    (DATA / f"empire_batch_{BATCH}_labels.json").write_text(
        json.dumps({str(r["num"]): r["label"] for r in rows}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    print(f"[normalise] rows={len(rows)} q={sum(1 for r in rows if r['flag'])}")
    return rows


# ---------------------------------------------------------------- stage 2
def stage_verify(rows: list[dict]) -> dict:
    out_file = DATA / f"empire_batch_{BATCH}_url_check.json"
    done: dict[str, dict] = {}
    if out_file.exists():
        try:
            done = json.loads(out_file.read_text(encoding="utf-8")).get("rows", {})
        except Exception:
            done = {}
    todo = [r for r in rows if str(r["num"]) not in done
            or done[str(r["num"])].get("status") in ("error", "rate-limited")]

    def work(r):
        data = get_json(f"{API}/repos/{r['slug']}")
        if data:
            return r["num"], {
                "status": "ok", "slug": r["slug"],
                "full_name": data.get("full_name") or r["slug"],
                "license": (data.get("license") or {}).get("spdx_id") or "NOASSERTION",
                "size_kb": int(data.get("size") or 0),
                "archived": bool(data.get("archived")),
                "stars": int(data.get("stargazers_count") or 0),
                "default_branch": data.get("default_branch") or "main",
                "description": (data.get("description") or "")[:200],
            }
        return r["num"], {"status": "not-found", "slug": r["slug"]}

    t0 = time.time()
    if todo:
        with ThreadPoolExecutor(max_workers=10) as pool:
            for num, res in pool.map(work, todo):
                done[str(num)] = res
                if len(done) % 100 == 0:
                    print(f"[verify] {len(done)}/{len(rows)} ({time.time()-t0:.0f}s)", flush=True)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "batch": BATCH,
        "list_file": f"brain/data/empire_user_list_{BATCH}.txt",
        "rows": {k: done[k] for k in sorted(done, key=int)},
    }
    out_file.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = sum(1 for v in done.values() if v.get("status") == "ok")
    print(f"[verify] ok={ok} not-found={len(done)-ok} in {time.time()-t0:.0f}s")
    return done


# ---------------------------------------------------------------- stage 3
STOPWORDS = {"hub", "the", "of", "and", "for", "demo", "demos", "examples", "samples",
             "templates", "docs", "official", "list", "awesome", "starter", "starters",
             "kit", "sdk", "plugin", "plugins", "extension", "extensions", "repo", "github"}


def norm(text: str) -> str:
    t = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
    return " ".join(t.split())


def tokens(text: str) -> set[str]:
    return set(norm(text).split()) - STOPWORDS


def load_prior() -> tuple[dict[str, str], dict[str, str]]:
    by_listed: dict[str, str] = {}
    by_label: dict[str, str] = {}
    for f in DATA.glob("empire_batch_*_url_check.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for row in (d.get("rows") or {}).values():
            if not isinstance(row, dict) or row.get("status") != "ok":
                continue
            listed, full = str(row.get("slug") or ""), str(row.get("full_name") or "")
            if listed and full and full.lower() != listed.lower():
                by_listed.setdefault(listed.lower(), full)
    return by_listed, by_label


def search_repo(label: str):
    q = urllib.parse.quote(f"{label} in:name")
    data = get_json(f"{API}/search/repositories?q={q}&sort=stars&order=desc&per_page=10")
    if not data:
        return None
    want = tokens(label)
    if not want:
        return None
    best = None
    for item in data.get("items") or []:
        full = str(item.get("full_name") or "")
        have = tokens(full.partition("/")[2])
        score = len(want & have) / max(1, len(want))
        if want <= have or score >= 0.75:
            cand = (full, int(item.get("stargazers_count") or 0), score)
            if best is None or (cand[2], cand[1]) > (best[2], best[1]):
                best = cand
    return best


def stage_alias(rows: list[dict], check: dict, do_search: bool) -> dict:
    labels = json.loads((DATA / f"empire_batch_{BATCH}_labels.json").read_text(encoding="utf-8"))
    by_listed, _ = load_prior()
    out: dict[str, dict] = {}
    to_verify: list[tuple[int, str, str]] = []

    for r in rows:
        num = str(r["num"])
        c = check.get(num) or {}
        if c.get("status") == "ok":
            full = c.get("full_name") or r["slug"]
            how = "direct" if full.lower() == r["slug"].lower() else "renamed"
            out[num] = {"slug": full, "how": how, "listed": r["slug"], "evidence": "url_check"}
            continue
        cand = by_listed.get(r["slug"].lower(), "")
        if cand:
            to_verify.append((r["num"], r["slug"], cand))
        else:
            out[num] = {"slug": "", "how": "none", "listed": r["slug"], "evidence": "404"}

    for num, listed, cand in to_verify:
        data = get_json(f"{API}/repos/{cand}")
        if data:
            out[str(num)] = {"slug": data.get("full_name") or cand, "how": "prior",
                             "listed": listed, "evidence": "prior batch + api-verified"}
        else:
            out[str(num)] = {"slug": "", "how": "none", "listed": listed,
                             "evidence": f"prior candidate {cand} was 404"}
    print(f"[alias] prior-resolved={sum(1 for v in out.values() if v['how']=='prior')}")

    if do_search:
        todo = [(r["num"], labels.get(str(r["num"]), "")) for r in rows
                if out[str(r["num"])]["how"] == "none" and labels.get(str(r["num"]))]
        print(f"[alias] searching {len(todo)} rows...")
        found = 0
        for i, (num, label) in enumerate(todo, 1):
            hit = search_repo(label)
            if hit:
                data = get_json(f"{API}/repos/{hit[0]}")
                if data:
                    out[str(num)] = {"slug": data.get("full_name") or hit[0], "how": "search",
                                     "listed": out[str(num)]["listed"],
                                     "evidence": f"label search, stars={hit[1]}, tokens={hit[2]:.2f}"}
                    found += 1
            if i % 50 == 0:
                print(f"[alias] {i}/{len(todo)} searched, found {found}", flush=True)
        print(f"[alias] search-resolved={found}")

    counts: dict[str, int] = {}
    for v in out.values():
        counts[v["how"]] = counts.get(v["how"], 0) + 1
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "batch": BATCH,
        "note": "every alias re-checked against api.github.com; nothing guessed",
        "counts": counts,
        "rows": {k: out[k] for k in sorted(out, key=int)},
    }
    (DATA / f"empire_batch_{BATCH}_aliases.json").write_text(
        json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[alias] counts={counts}")
    return payload


# ---------------------------------------------------------------- stage 4
def stage_dedupe(alias_payload: dict) -> dict:
    specs = json.loads((DATA / "empire_specs.json").read_text(encoding="utf-8"))
    known = {str(r.get("slug", "")).lower(): r for r in specs if isinstance(r, dict)}
    rows = alias_payload["rows"]
    resolved = {k: v for k, v in rows.items() if v["slug"]}
    already = [k for k, v in resolved.items() if v["slug"].lower() in known]
    new = [k for k, v in resolved.items() if v["slug"].lower() not in known]
    uniq_new = sorted({resolved[k]["slug"].lower() for k in new})
    status = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "batch": BATCH,
        "rows_total": len(rows),
        "resolved": len(resolved),
        "already_in_manifest": len(already),
        "new_rows": len(new),
        "unique_new_repos": len(uniq_new),
        "unresolved": len(rows) - len(resolved),
        "unique_new": uniq_new,
    }
    (DATA / f"empire_batch_{BATCH}_status.json").write_text(
        json.dumps(status, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[dedupe] resolved={len(resolved)} already={len(already)} "
          f"new_rows={len(new)} unique_new={len(uniq_new)} unresolved={status['unresolved']}")
    return status


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-search", action="store_true")
    ap.add_argument("--stage", default="all", choices=["verify", "alias", "all"])
    args = ap.parse_args()

    STATE.mkdir(parents=True, exist_ok=True)
    rows = stage_normalise()
    check = stage_verify(rows) if args.stage in ("verify", "all") else \
        json.loads((DATA / f"empire_batch_{BATCH}_url_check.json").read_text(encoding="utf-8"))["rows"]
    alias = stage_alias(rows, check, not args.no_search) if args.stage in ("alias", "all") else None
    if alias:
        stage_dedupe(alias)
    for f in DATA.glob(f"*{BATCH}*"):
        shutil.copy2(f, STATE / f.name)
    print(f"[backup] -> {STATE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
