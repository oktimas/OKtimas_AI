# -*- coding: utf-8 -*-
"""Upstream verification for the user's 1000-row batch (691 new queue repos).

Checks every repo of `docs/repo_queue_parts/batch_user_1000_2026-12-08` on
github.com: does it exist, was it renamed/redirected, is it archived, and which
license does its repo page declare. Results are cached in
docs/repo_batch1000_url_check_2026-12-08.json so a re-run resumes.

--apply writes the outcome back into docs/oktimas_repo_queue.json, touching only
the 691 batch rows (status / license / canonical repo / note / checked ts):

    ok + license          -> LICENSE_VERIFIED_ADAPTER_ADDED
    ok + archived         -> ARCHIVED_UPSTREAM_ADAPTER_ADDED
    ok + no license file  -> ADAPTER_ADDED_NO_LICENSE_FILE
    404 / private / gone  -> UNAVAILABLE_UPSTREAM

Usage:
    python -B scripts/verify_repo_batch1000_urls.py [--limit N] [--workers 5] [--apply]
    python -B scripts/verify_repo_batch1000_urls.py --report
"""
from __future__ import annotations

import argparse
import concurrent.futures as futures
import datetime
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
QUEUE = os.path.join(DOCS, "oktimas_repo_queue.json")
OUT = os.path.join(DOCS, "repo_batch1000_url_check_2026-12-08.json")
SOURCE_TAG = "batch_user_1000_2026-12-08"

UA = {"User-Agent": "Mozilla/5.0 (compatible; OKTIMAS-repo-check/1.0)"}
SPDX_PAT = re.compile(r'"license":\{"spdxId":"([^"]*)","name":"([^"]*)"\}')
LIC_PAT = re.compile(r'>([A-Za-z0-9.\-+ ]{2,40} license)</a>')
CANON_PAT = re.compile(
    r'<link rel="canonical" href="https://github\.com/([^"/]+/[^"/?#]+)"', re.I)
ARCHIVED = re.compile(r"repository has been archived|This repository was archived", re.I)


def fetch(url: str):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as fh:
        return fh.geturl(), fh.read().decode("utf-8", "replace")


def fetch_retry(url: str, tries: int = 4):
    """Fetch with backoff on rate limits / transient 5xx."""
    last = None
    for attempt in range(tries):
        try:
            return fetch(url)
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (429, 403, 502, 503, 504):
                time.sleep((2 ** attempt) * 3 + random.random() * 2)
                continue
            raise
        except Exception as exc:  # noqa: BLE001  (timeouts, resets)
            last = exc
            time.sleep((2 ** attempt) * 2 + random.random())
    raise last  # type: ignore[misc]


def check(repo: str) -> dict:
    url = "https://github.com/" + repo
    row = {"repo": repo, "url": url, "status": "unknown", "canonical": repo,
           "redirected": False, "license": None, "license_name": None,
           "archived": False, "http": None, "error": None}
    try:
        final, html = fetch_retry(url)
    except urllib.error.HTTPError as exc:
        row["status"] = "missing"
        row["http"] = exc.code
        return row
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error"
        row["error"] = str(exc)[:200]
        return row

    row["status"] = "ok"
    row["http"] = 200
    m = CANON_PAT.search(html)
    canonical = (m.group(1) if m else final.split("github.com/", 1)[-1]).strip("/")
    row["canonical"] = canonical
    row["redirected"] = canonical.lower() != repo.lower()

    spdx = SPDX_PAT.search(html)
    if spdx and spdx.group(1).strip():
        row["license"] = spdx.group(1).strip()
        row["license_name"] = re.sub(r"\s+", " ", spdx.group(2)).strip()
    else:
        lic = LIC_PAT.search(html)
        if lic:
            label = re.sub(r"\s+", " ", lic.group(1)).strip()
            label = re.sub(r"\s+license$", "", label, flags=re.I).strip(" -\u2014")
            if 1 < len(label) <= 60:
                row["license"] = label
    row["archived"] = bool(ARCHIVED.search(html))
    return row


def batch_entries(queue: list) -> list:
    out = []
    for e in queue:
        for s in (e.get("sources") or []):
            if SOURCE_TAG in (s.get("source") or ""):
                out.append(e)
                break
    return out


def classify(row: dict) -> tuple:
    """Return (queue_status, license_value, note_suffix)."""
    if row["status"] != "ok":
        why = ("http-%s" % row["http"]) if row["http"] else (row.get("error") or "unknown")
        return "UNAVAILABLE_UPSTREAM", None, "upstream check: not reachable (%s)" % why
    lic = row.get("license")
    note = []
    if row.get("redirected"):
        note.append("renamed upstream -> %s" % row["canonical"])
    if row.get("archived"):
        note.append("upstream archived")
    if lic:
        return ("ARCHIVED_UPSTREAM_ADAPTER_ADDED" if row["archived"]
                else "LICENSE_VERIFIED_ADAPTER_ADDED"), lic, "; ".join(note)
    return ("ARCHIVED_UPSTREAM_ADAPTER_ADDED" if row["archived"]
            else "ADAPTER_ADDED_NO_LICENSE_FILE"), "NOASSERTION", "; ".join(note)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    if args.report:
        if not os.path.exists(OUT):
            print("no report yet:", OUT)
            return 1
        data = json.load(open(OUT, encoding="utf-8"))
        for r in data["rows"]:
            print("%-8s %-55s -> %-55s | %s%s" % (
                r["status"], r["repo"], r["canonical"], r.get("license") or "-",
                " | archived" if r["archived"] else ""))
        return 0

    queue = json.load(open(QUEUE, encoding="utf-8"))
    entries = batch_entries(queue)
    repos = [e["repo"] for e in entries]
    print("batch queue entries: %d" % len(repos), flush=True)

    cache = {}
    if os.path.exists(OUT) and not args.refresh:
        cache = {r["repo"]: r for r in json.load(open(OUT, encoding="utf-8"))["rows"]}
        print("cached rows: %d" % len(cache), flush=True)

    pending = [r for r in repos if r not in cache]
    if args.limit:
        pending = pending[: args.limit]
    print("pending: %d | workers: %d" % (len(pending), args.workers), flush=True)

    def save():
        ordered = [cache[r] for r in repos if r in cache]
        tmp = OUT + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"checked_ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       "rows": ordered}, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, OUT)

    done = 0
    with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(check, r): r for r in pending}
        for fut in futures.as_completed(futs):
            repo = futs[fut]
            try:
                row = fut.result()
            except Exception as exc:  # noqa: BLE001
                row = {"repo": repo, "url": "https://github.com/" + repo,
                       "status": "error", "canonical": repo, "redirected": False,
                       "license": None, "license_name": None, "archived": False,
                       "http": None, "error": str(exc)[:200]}
            cache[repo] = row
            done += 1
            if done % 25 == 0 or done == len(pending):
                print("checked %d/%d" % (done, len(pending)), flush=True)
                save()

    save()
    rows = [cache[r] for r in repos if r in cache]
    ok = [r for r in rows if r["status"] == "ok"]
    missing = [r for r in rows if r["status"] == "missing"]
    errored = [r for r in rows if r["status"] == "error"]
    renamed = [r for r in ok if r.get("redirected")]
    archived = [r for r in ok if r.get("archived")]
    licensed = [r for r in ok if r.get("license")]
    print("total %d | ok %d | missing %d | error %d | renamed %d | archived %d | license found %d"
          % (len(rows), len(ok), len(missing), len(errored), len(renamed), len(archived), len(licensed)))

    if args.apply:
        by_repo = {e["repo"]: e for e in entries}
        stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        changed = 0
        for row in rows:
            entry = by_repo.get(row["repo"])
            if entry is None:
                continue
            status, lic, note = classify(row)
            if entry.get("status") != status or entry.get("license") != lic:
                changed += 1
            entry["status"] = status
            entry["license"] = lic
            entry["upstream_checked_ts"] = stamp
            entry["canonical_repo"] = row["canonical"]
            entry["upstream_archived"] = bool(row.get("archived"))
            if note:
                base = (entry.get("note") or "").strip()
                entry["note"] = (base + ("; " if base else "") + note)[:400]
            if row.get("license_name"):
                entry["license_name"] = row["license_name"]
        payload = json.dumps(queue, ensure_ascii=False, indent=1) + "\n"
        tmp = QUEUE + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(payload)
        written = False
        for attempt in range(8):  # OneDrive / antivirus briefly locks the target
            try:
                os.replace(tmp, QUEUE)
                written = True
                break
            except PermissionError:
                time.sleep(1.5 * (attempt + 1))
        if not written:
            with open(QUEUE, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(payload)
            try:
                os.remove(tmp)
            except OSError:
                pass
            print("note: os.replace blocked by a file lock, wrote in place")
        print("queue updated: %d rows changed, %d batch rows total" % (changed, len(entries)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
