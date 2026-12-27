# -*- coding: utf-8 -*-
"""OKTIMAS Galaxy Manifest — Hassan ki 890-repo master list (2026-12-10).

Ye module hi mission ka single source of truth hai:
  * id       — Hassan ki list ka number (1..890), stable
  * name     — short display name
  * url      — jo link Hassan ne diya (ya jo sahi resolved hua)
  * note     — "check" (verify karna), "org" (org-level), "builtin" (kernel/
               stdlib/tool ka hissa), "skip" (pehle se done / jaan bujh ke
               choda), "dup" (duplicate reference), "unresolved" (link sahi
               nahi mila)

Chunks (`chunks/cNN.py`) me data hai — 9 chunks x ~100 entries. Loader
validate karta hai: ids 1..890, koi duplicate nahi, koi gap nahi.

Usage:
    python -m scripts.galaxy.manifest verify
    python -m scripts.galaxy.manifest json data/galaxy/manifest.json
"""
from __future__ import annotations

import importlib
import json
import os
import re
import sys
from typing import Iterable

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CATEGORY_BANDS = [
    (21, "window-manager"),
    (29, "desktop-shell"),
    (35, "init-system"),
    (44, "mobile-os"),
    (56, "browser"),
    (71, "mail-groupware"),
    (94, "messaging"),
    (101, "file-transfer"),
    (119, "download-torrent"),
    (128, "music-player"),
    (139, "video-tv"),
    (143, "camera-nas"),
    (152, "backup-imaging"),
    (173, "disk-filesystem"),
    (186, "kernel-tracing-boot"),
    (198, "itam-rmm"),
    (223, "remote-ssh-network"),
    (236, "dfir-threatintel"),
    (243, "security-offensive"),
    (252, "smartcontract-audit"),
    (276, "crypto-wallet-web3"),
    (304, "knowledge-productivity"),
    (308, "finance"),
    (330, "media-3d-audio"),
    (335, "laser-cnc"),
    (360, "hw-fpga-embedded"),
    (384, "ham-radio-sdr"),
    (408, "cloud-distro"),
    (426, "android-ios"),
    (454, "gaming-media-server"),
    (474, "iot-mqtt"),
    (488, "identity-secrets"),
    (500, "packet-capture-emulation"),
    (513, "network-simulation"),
    (532, "k8s-networking"),
    (566, "k8s-tooling-containers"),
    (593, "virt-sdn-storage"),
    (607, "storage"),
    (696, "file-sync-terminal-monitoring"),
    (700, "debugging"),
    (735, "profiling-backup-certs"),
    (770, "web-servers-frameworks"),
    (812, "web-frameworks"),
    (830, "rack-async"),
    (866, "queues-workflow-mlops"),
    (890, "visualization"),
]


def category_for(rid: int) -> str:
    for max_id, cat in CATEGORY_BANDS:
        if rid <= max_id:
            return cat
    return "general"


def _flags(note: str) -> set[str]:
    return {p.strip() for p in (note or "").split("|") if p.strip()}


def _load_fixes() -> dict:
    """url_fixes_manual.json (hand-verified) + url_fixes.json (auto, high-conf).

    Auto fixes sirf tab lagti hain jab confidence >= 0.85 ho — warna naam
    milte-julte projects (jaise do "Taiga") galat integrate ho jate hain.
    """
    out: dict = {}
    auto = os.path.join(BASE, "data", "galaxy", "url_fixes.json")
    manual = os.path.join(BASE, "data", "galaxy", "url_fixes_manual.json")
    try:
        if os.path.isfile(auto):
            with open(auto, encoding="utf-8") as fh:
                for rid, row in json.load(fh).items():
                    if not isinstance(row, dict) or str(rid).startswith("_"):
                        continue
                    if row.get("status") == "fixed" and float(row.get("confidence") or 0) >= 0.85:
                        out[str(rid)] = row
        if os.path.isfile(manual):
            with open(manual, encoding="utf-8") as fh:
                for rid, row in json.load(fh).items():
                    if not isinstance(row, dict) or str(rid).startswith("_"):
                        continue
                    if row.get("url"):
                        out[str(rid)] = dict(row, status="fixed", confidence=1.0,
                                             source="manual")
    except Exception:  # noqa: BLE001 — corrupt fix file kabhi manifest na tode
        return out
    return out


def kind_of(note: str) -> str:
    """Ekte class: repo | org | builtin | skip."""
    f = _flags(note)
    if any(x.startswith("builtin") for x in f):
        return "builtin"
    if any(x == "skip" for x in f):
        return "skip"
    if "org" in f:
        return "org"
    return "repo"


_HOST_OWNER = re.compile(r"(?:github|gitlab|codeberg|framagit)\.(?:com|org)/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")


def split_owner_repo(url: str) -> tuple[str, str]:
    """Return (owner, repo) — org-level links ke liye repo empty."""
    m = _HOST_OWNER.search(url or "")
    if m:
        owner, repo = m.group(1), m.group(2).removesuffix(".git")
        if repo in ("", "."):
            return owner, ""
        return owner, repo
    return "", ""


def slug_for(url: str, name: str) -> str:
    """Filesystem-safe slug: owner__repo (ya name agar generic host)."""
    owner, repo = split_owner_repo(url)
    if owner and repo:
        return f"{owner}__{repo}"
    tail = (url or name or "unknown").rstrip("/").split("/")[-1]
    tail = re.sub(r"[^A-Za-z0-9_.-]+", "-", tail) or name or "unknown"
    return f"web__{tail}"


def load_entries() -> list[dict]:
    """Chunks import kar ke normalized rows banao (sorted by id).

    `data/galaxy/url_fixes.json` (resolve_urls.py ka output) yahan apply hota
    hai — chunks Hassan ki original list jaisi hi rehti hain, fix alag record.
    """
    fixes = _load_fixes()
    rows: list[dict] = []
    for i in range(1, 10):
        mod = importlib.import_module(f"scripts.galaxy.chunks.c{i:02d}")
        for rid, name, url, note in mod.ENTRIES:
            fix = fixes.get(str(int(rid))) or {}
            if fix.get("status") == "fixed" and fix.get("url"):
                url = fix["url"]
                note = (note + "|url-fixed") if note else "url-fixed"
            kind = kind_of(note)
            owner, repo = split_owner_repo(url)
            rows.append({
                "id": int(rid),
                "name": name,
                "url": url,
                "note": note,
                "flags": sorted(_flags(note)),
                "kind": kind,
                "owner": owner,
                "repo": repo,
                "slug": slug_for(url, name),
                "category": category_for(int(rid)),
                "needs_work": kind == "repo",
            })
    rows.sort(key=lambda r: r["id"])
    return rows


def verify(rows: list[dict]) -> list[str]:
    problems: list[str] = []
    ids = [r["id"] for r in rows]
    if len(ids) != 890:
        problems.append(f"count {len(ids)} != 890")
    if ids != list(range(1, 891)):
        missing = sorted(set(range(1, 891)) - set(ids))
        dups = sorted({i for i in ids if ids.count(i) > 1})
        if missing:
            problems.append(f"missing ids: {missing[:20]}{'...' if len(missing) > 20 else ''}")
        if dups:
            problems.append(f"duplicate ids: {dups[:20]}")
    seen_slugs: dict[str, int] = {}
    for r in rows:
        if r["kind"] != "repo":
            continue
        if any(f.startswith("dup") for f in r["flags"]):
            continue  # jaan bujh ke duplicate (jaise appimaged -> go-appimage)
        key = r["slug"].lower()
        if key in seen_slugs and r["slug"] != "web__":
            problems.append(f"duplicate slug {r['slug']} (ids {seen_slugs[key]}, {r['id']})")
        seen_slugs.setdefault(key, r["id"])
    return problems


def summary(rows: Iterable[dict]) -> dict:
    out = {"total": 0, "repo": 0, "skip": 0, "builtin": 0, "org": 0,
           "check": 0, "unresolved": 0, "categories": {}}
    for r in rows:
        out["total"] += 1
        out[r["kind"]] = out.get(r["kind"], 0) + 1
        if "check" in r["flags"]:
            out["check"] += 1
        if "unresolved" in r["flags"]:
            out["unresolved"] += 1
        out["categories"][r["category"]] = out["categories"].get(r["category"], 0) + 1
    return out


def _main(argv: list[str]) -> int:
    if BASE not in sys.path:
        sys.path.insert(0, BASE)
    rows = load_entries()
    problems = verify(rows)
    if not argv or argv[0] == "verify":
        s = summary(rows)
        print(f"galaxy entries : {s['total']}")
        print(f"  repo         : {s['repo']}")
        print(f"  skip         : {s['skip']}")
        print(f"  builtin      : {s['builtin']}")
        print(f"  org          : {s['org']}")
        print(f"  check flags  : {s['check']}")
        print(f"  unresolved   : {s['unresolved']}")
        if problems:
            print("PROBLEMS:")
            for p in problems:
                print("  -", p)
            return 1
        print("RESULT: MANIFEST-OK")
        return 0
    if argv[0] == "json":
        out = argv[1] if len(argv) > 1 else os.path.join(BASE, "data", "galaxy", "manifest.json")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump({"generated": "2026-12-10", "source": "Hassan 890-repo list",
                       "summary": summary(rows), "entries": rows}, fh,
                      indent=1, ensure_ascii=False)
        print("wrote", out)
        return 0 if not problems else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
