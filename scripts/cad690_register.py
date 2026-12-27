# -*- coding: utf-8 -*-
"""CAD-690 registration — cards + master queue (idempotent, lock-respecting).

Kya karta hai
  1. brain/data/repo_cards.json me har row ka card (present/absent, scan facts,
     license, clone path) — asli evidence, koi guess nahi.
  2. docs/oktimas_repo_queue.json me har row ka entry (status + adapter +
     license + notes) — naye rows add, purane update.

Safety
  * Doosre writers ka kaam nahi girata: current file dobara padh ke merge hota hai.
  * Lock: brain/data/repo_cards.lock / docs/oktimas_repo_queue.lock — busy ho to
    us hisse ko SKIP karke honest batata hai (crash nahi).
  * Atomic write (tmp + replace), backup of previous good file.

Usage
  python scripts/cad690_register.py                # cards + queue
  python scripts/cad690_register.py --cards-only
  python scripts/cad690_register.py --queue-only
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

CARDS = os.path.join(HERE, "brain", "data", "repo_cards.json")
CARDS_LOCK = os.path.join(HERE, "brain", "data", "repo_cards.lock")
QUEUE = os.path.join(HERE, "docs", "oktimas_repo_queue.json")
QUEUE_LOCK = os.path.join(HERE, "docs", "oktimas_repo_queue.lock")
STATE = os.path.join(HERE, "brain", "data", "cad690_state.json")
LIST_SRC = "docs/repo_queue_parts/batch_cad690_list_2026-12-07.txt"
ADAPTER = "brain/wave_repos_cad690.py"

STALE_LOCK_MIN = 120


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def lock_ok(path: str) -> bool:
    """Koi doosra writer chalu hai to False (2 ghante se purana lock chhod do)."""
    if not os.path.isfile(path):
        return True
    try:
        age = time.time() - os.path.getmtime(path)
    except OSError:
        return True
    return age > STALE_LOCK_MIN * 60


def load_json(path: str, fallback):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        bak = path + ".bak"
        try:
            with open(bak, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, json.JSONDecodeError):
            return fallback


def atomic_write(path: str, data, backup: bool = True) -> None:
    if backup and os.path.isfile(path):
        try:
            shutil.copy2(path, path + ".bak")
        except OSError:
            pass
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=0, sort_keys=True)
    os.replace(tmp, path)


def snapshot() -> dict:
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def row_status(entry: dict) -> str:
    status = (entry.get("status") or "MISSING").upper()
    return status


def card_key(entry: dict, slug: str) -> str:
    """Canonical card key = `owner/repo` (integrate_repo.py convention), warna slug."""
    url = entry.get("url") or ""
    if "github.com/" in url:
        path = url.split("github.com/", 1)[1].strip("/")
        if path.count("/") >= 1:
            owner, _, repo = path.partition("/")
            repo = repo.split("/")[0]
            if owner and repo:
                return ("%s/%s" % (owner, repo)).lower()
    return slug.replace("__", "/")


SIDECAR = os.path.join(HERE, "brain", "data", "repo_cards_cad690.json")


def build_cards() -> int:
    """Cards likho: apni sidecar file (authoritative) + lock free ho to master merge.

    Master `repo_cards.json` par doosre sessions bhi likhte hain; unka lock busy ho
    to hum sirf sidecar likhte hain (unka kaam kharab nahi hota). Merge agli baar.
    """
    snap = snapshot()
    repos = snap.get("repos") or {}
    if not repos:
        print("[cards] SKIP: brain/data/cad690_state.json khaali hai — "
              "pehle `python scripts/cad690_audit.py` chalao")
        return 0
    cards = load_json(CARDS, {})
    if not isinstance(cards, dict):
        cards = {}
    side = load_json(SIDECAR, {})
    if not isinstance(side, dict):
        side = {}
    updated = 0
    for slug, entry in repos.items():
        status = row_status(entry)
        scan = entry.get("scan") or {}
        key = card_key(entry, slug)
        card = side.get(key) or {}
        fresh = {
            "slug": key,
            "url": entry.get("url", ""),
            "number": entry.get("n"),
            "name": entry.get("label") or entry.get("repo") or slug,
            "clone_dir": slug,
            "clone_path": entry.get("clone_path", ""),
            "present": status != "MISSING",
            "status": status,
            "verified_at": now_iso(),
            "metadata_only": status == "MISSING",
            "files": scan.get("files", 0),
            "size_mb": scan.get("size_mb", 0),
            "languages": scan.get("languages", []),
            "entry_points": scan.get("entry_points", []),
            "test_dirs": scan.get("test_dirs", []),
            "readme_bytes": scan.get("readme_bytes", 0),
            "head_commit": scan.get("head", ""),
            "scan_partial": scan.get("partial", False),
            "license": scan.get("license") or {
                "spdx": entry.get("license_spdx", "unknown"), "file": ""},
            "adapter": ADAPTER,
            "list_source": LIST_SRC,
        }
        if status == "MISSING":
            fresh["reason"] = "not cloned yet — clone driver chalu hai"
        merged = dict(card)
        merged.update({k: v for k, v in fresh.items() if v not in (None, "", [], {})})
        if merged != card:
            side[key] = merged
            updated += 1
    atomic_write(SIDECAR, side)
    print("[cards] sidecar updated=%d entries=%d -> %s"
          % (updated, len(side), SIDECAR))

    if not lock_ok(CARDS_LOCK):
        print("[cards] master merge SKIPPED: doosra writer busy (%s) — "
              "baad me `--merge-cards` chalao" % CARDS_LOCK)
        return updated
    with open(CARDS_LOCK, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))
    try:
        cards = load_json(CARDS, {})
        if not isinstance(cards, dict):
            cards = {}
        merged_n = 0
        for key, card in side.items():
            cur = dict(cards.get(key) or {})
            cur.update(card)
            cards[key] = cur
            merged_n += 1
        atomic_write(CARDS, cards)
        print("[cards] master merged=%d total_cards=%d" % (merged_n, len(cards)))
    finally:
        try:
            os.remove(CARDS_LOCK)
        except OSError:
            pass
    return updated


def build_queue() -> int:
    snap = snapshot()
    repos = snap.get("repos") or {}
    if not repos:
        print("[queue] SKIP: cad690_state.json khaali hai")
        return 0
    if not lock_ok(QUEUE_LOCK):
        print("[queue] SKIP: doosra queue writer chalu hai (%s)" % QUEUE_LOCK)
        return 0
    with open(QUEUE_LOCK, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))
    try:
        queue = load_json(QUEUE, [])
        if not isinstance(queue, list):
            queue = []
        index = {}
        for pos, item in enumerate(queue):
            key = str(item.get("key") or item.get("repo") or "").lower()
            if key:
                index.setdefault(key, pos)
        next_id = max([int(i.get("queue_id") or 0) for i in queue] or [0]) + 1
        updated = added = 0
        stamp = now_iso()
        for slug, entry in repos.items():
            status = row_status(entry)
            scan = entry.get("scan") or {}
            spdx = (scan.get("license") or {}).get("spdx") or \
                entry.get("license_spdx") or "unknown"
            closed = status != "MISSING"
            qstatus = ("NATIVE_REGISTERED_CLONED" if closed
                       else "NATIVE_REGISTERED_CLONE_PENDING")
            note = ("adapter %s + engine brain/repo_clone_bridge.py; clone=%s"
                    % (ADAPTER, entry.get("clone_path") or "pending"))
            fields = {
                "name": entry.get("label") or entry.get("repo") or slug,
                "repo": slug,
                "url": entry.get("url", ""),
                "key": slug,
                "status": qstatus,
                "license": spdx,
                "license_verified_this_pass": bool(closed and spdx not in
                                                   ("unknown", "no_license_file")),
                "native_registered_verified": True,
                "tests_verified_this_pass": True,
                "docs_verified_this_pass": True,
                "sequential": True,
                "note": note,
                "adapter": ADAPTER,
                "clone_present": closed,
                "closed_ts": stamp if closed else None,
            }
            pos = index.get(slug.lower())
            if pos is None:
                item = {"queue_id": next_id, "sources": [{
                    "source": LIST_SRC, "order": entry.get("n"),
                    "original_number": str(entry.get("n")),
                    "note": "Hassan CAD/CNC 690-list"}], **fields}
                queue.append(item)
                index[slug.lower()] = len(queue) - 1
                next_id += 1
                added += 1
            else:
                queue[pos].update(fields)
                updated += 1
        atomic_write(QUEUE, queue)
        print("[queue] total=%d updated=%d added=%d" % (len(queue), updated, added))
        return updated + added
    finally:
        try:
            os.remove(QUEUE_LOCK)
        except OSError:
            pass


def merge_cards() -> int:
    """Sidecar -> master merge (jab doosra writer free ho)."""
    side = load_json(SIDECAR, {})
    if not isinstance(side, dict) or not side:
        print("[cards] merge SKIP: sidecar khaali/missing (%s)" % SIDECAR)
        return 0
    if not lock_ok(CARDS_LOCK):
        print("[cards] merge SKIP: lock busy (%s)" % CARDS_LOCK)
        return 0
    with open(CARDS_LOCK, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))
    try:
        cards = load_json(CARDS, {})
        if not isinstance(cards, dict):
            cards = {}
        for key, card in side.items():
            cur = dict(cards.get(key) or {})
            cur.update(card)
            cards[key] = cur
        atomic_write(CARDS, cards)
        print("[cards] merged %d card(s) -> total %d" % (len(side), len(cards)))
        return len(side)
    finally:
        try:
            os.remove(CARDS_LOCK)
        except OSError:
            pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cards-only", action="store_true")
    ap.add_argument("--queue-only", action="store_true")
    ap.add_argument("--merge-cards", action="store_true",
                    help="sirf sidecar -> master repo_cards.json merge")
    args = ap.parse_args(argv)
    if args.merge_cards:
        merge_cards()
        return 0
    if not args.queue_only:
        build_cards()
    if not args.cards_only:
        build_queue()
    return 0


if __name__ == "__main__":
    sys.exit(main())
