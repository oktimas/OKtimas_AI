"""File-proof licence pass for the WHOLE programme (all lists).

Contract (same standard as batch 650c, `tests/test_empire_batch_650c.py`):

    license_verified is True  <=>  licence kisi ASLI file se parhi gayi
    license_source: "file" (raw LICENSE read) | "git-show" (clone)
                    | "api-metadata" (GitHub summary only) | "none"

Kyun
    Manifest me 5,000+ rows purane (narme) standard par `license_verified`
    le rahe the — GitHub ke summary par. Ye script har row ke liye asli LICENSE
    file parhti hai (raw.githubusercontent.com par `HEAD` ref, is liye branch
    name ki zaroorat nahi) aur audited classifier se SPDX nikalta hai.

Honesty rules
    * file nahi mili   -> verified False, source "api-metadata" ya "none"
    * non-GitHub host  -> koi khayali proof nahi; source "unverified-host"
    * pehle se "file"  -> chhua nahi jata (idempotent, resumable)
    * ledger me evidence URL per row; manifest me fakhr se bara saaf status

    python scripts/licence_file_proof.py --limit 20      # test run
    python scripts/licence_file_proof.py --workers 8     # poora programme
    python scripts/licence_file_proof.py --apply-only    # sirf manifest apply
    python scripts/licence_file_proof.py --verify        # sirf ginno
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain.license_detect import classify as _classify  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
LEDGER = ROOT / "brain" / "data" / "empire_licence_proof.json"
UA = {"User-Agent": "oktimas-licence-proof"}
NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst",
         "COPYING", "COPYING.md", "LICENCE", "License", "license")
NOT_A_LICENCE = {"", "NOASSERTION", "NONE", "NOT-FOUND", "RATE-LIMITED",
                 "unverified", "unknown"}
_LOCK = threading.Lock()


def already_proven(source: str) -> bool:
    """Koi bhi source jo asli file/clone/card ka proof batata ho — chhedna nahi.

    Is workspace me kai agents likhte hain; unke detailed evidence strings
    (`github:main/LICENSE`, `repo_cards:clone`, `git-show`, `file`) girnay nahi
    chahiye. Sirf `unset` / `none` / `api-metadata` / `unverified-host` dobara
    jaanche jate hain.
    """
    src = str(source or "").strip().lower()
    if src in ("", "unset", "none", "api-metadata", "unverified-host"):
        return False
    return True


def _get(url: str, limit: int = 200000) -> str:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read(limit).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 - 404/timeout is "no evidence", never a guess
        return ""


def read_licence(slug: str) -> dict | None:
    """Read the real licence file for a github slug. None = no evidence."""
    for name in NAMES:
        url = "https://raw.githubusercontent.com/%s/HEAD/%s" % (slug, name)
        text = _get(url)
        stripped = text.strip()
        if not stripped or len(stripped) < 60 or "<html" in text[:200].lower():
            continue
        spdx = _classify(text)
        if not spdx:
            continue
        return {"license": spdx, "verified": True, "license_source": "file",
                "license_detail": "%s (read from %s)" % (spdx, name),
                "evidence": url}
    return None


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return default


def save_ledger(ledger: dict) -> None:
    tmp = LEDGER.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(ledger, indent=1, ensure_ascii=False, sort_keys=True),
                   encoding="utf-8")
    os.replace(tmp, LEDGER)


def host_of(row: dict) -> str:
    host = str(row.get("host") or "").strip()
    if host:
        return host
    return "github.com" if "/" in str(row.get("slug", "")) else "unknown"


def resolve_one(slug: str) -> tuple[str, dict | None]:
    return slug, read_licence(slug)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--apply-only", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    rows = load_json(SPECS_FILE, [])
    if not isinstance(rows, list):
        print("manifest is not a list — refusing to touch it")
        return 2
    ledger = load_json(LEDGER, {})

    # ---- what still needs file proof ------------------------------------- #
    todo = []
    for row in rows:
        slug = str(row.get("slug", "")).strip()
        if not slug:
            continue
        source = str(row.get("license_source") or "")
        if not args.force and already_proven(source):
            continue
        # `none` ka matlab pehle hi saabit ho chuka hai ke LICENSE file nahi hai;
        # dobara network par nahi jate (sirf --force par).
        if not args.force and source == "none":
            continue
        if not args.force and already_proven((ledger.get(slug.lower()) or {}).get("license_source")):
            continue
        host = host_of(row)
        if host != "github.com":
            continue                      # no raw GitHub file to read
        todo.append(slug)
    if args.limit:
        todo = todo[: args.limit]

    print("rows: %d · need file proof: %d · ledger: %d · workers: %d"
          % (len(rows), len(todo), len(ledger), args.workers), flush=True)

    if not args.apply_only and not args.verify and todo:
        done = proved = 0
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futures = [pool.submit(resolve_one, slug) for slug in todo]
            for fut in as_completed(futures):
                slug, got = fut.result()
                key = slug.lower()
                rec = dict(ledger.get(key) or {})
                rec["slug"] = slug
                if got:
                    rec.update(got)
                    proved += 1
                elif rec.get("license_source") != "file":
                    api_spdx = str(rec.get("license") or "")
                    if api_spdx in NOT_A_LICENCE:
                        api_spdx = ""
                    rec.update({
                        "license": api_spdx or "unverified",
                        "verified": False,
                        "license_source": "api-metadata" if api_spdx else "none",
                        "license_detail": str(rec.get("license_detail")
                                               or "no LICENSE file at HEAD on GitHub"),
                    })
                with _LOCK:
                    ledger[key] = rec
                done += 1
                if done % 100 == 0:
                    with _LOCK:
                        save_ledger(ledger)
                    print("  %d/%d (file proof %d)" % (done, len(todo), proved), flush=True)
        save_ledger(ledger)
        print("fetch pass done: %d rows · file proof %d" % (done, proved), flush=True)

    # ---- apply ledger -> manifest ---------------------------------------- #
    def facts_for(row: dict) -> dict | None:
        key = str(row.get("slug", "")).lower()
        if not key:
            return None
        # kisi doosre agent ne pehle se asli proof diya hai -> uski row chhodo
        if already_proven(row.get("license_source")):
            return None
        rec = ledger.get(key)
        host = host_of(row)
        if rec and already_proven(rec.get("license_source")):
            return {"license": rec.get("license") or row.get("license") or "unverified",
                    "license_verified": bool(rec.get("license")),
                    "license_detail": rec.get("license_detail", ""),
                    "license_source": rec.get("license_source")}
        if host != "github.com":
            lic = str(row.get("license") or "")
            if lic in NOT_A_LICENCE:
                lic = "unverified"
            return {"license": lic, "license_verified": False,
                    "license_detail": str(row.get("license_detail")
                                          or "not a GitHub repo — no licence file read"),
                    "license_source": "unverified-host"}
        if rec:
            return {"license": str(rec.get("license") or "unverified"),
                    "license_verified": False,
                    "license_detail": str(rec.get("license_detail")
                                          or row.get("license_detail") or ""),
                    "license_source": str(rec.get("license_source") or "none")}
        return None

    changed = 0
    for row in rows:
        facts = facts_for(row)
        if not facts:
            continue
        if any(row.get(k) != v for k, v in facts.items()):
            row.update(facts)
            changed += 1

    src = Counter(str(r.get("license_source") or "unset") for r in rows)
    ver = sum(1 for r in rows if r.get("license_verified"))
    print("manifest: %d rows · changed %d · verified %d (%.1f%%) · source %s"
          % (len(rows), changed, ver, 100.0 * ver / max(1, len(rows)),
             json.dumps(dict(sorted(src.items(), key=lambda kv: -kv[1])))), flush=True)

    if args.verify:
        return 0
    if not changed and not args.force:
        print("manifest already up to date — not rewritten")
        return 0

    # re-read right before writing so another session's rows are never dropped
    fresh = load_json(SPECS_FILE, [])
    known = {str(r.get("slug", "")).lower(): r for r in fresh}
    for row in rows:
        key = str(row.get("slug", "")).lower()
        target = known.get(key)
        if target is None:
            continue
        facts = facts_for(row)
        if facts:
            target.update(facts)
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(fresh, indent=1, ensure_ascii=False), encoding="utf-8")
    # OneDrive/AV doosre writer ke sath file ko pakad kar rakhta hai — retry.
    last = None
    for attempt in range(8):
        try:
            os.replace(tmp, SPECS_FILE)
            last = None
            break
        except PermissionError as exc:      # WinError 5 / 32
            last = exc
            time.sleep(0.4 * (attempt + 1))
    if last is not None:
        print("manifest write blocked (%s) — ledger me facts safe hain, "
              "file baad me apply hogi" % last)
        return 3
    print("wrote manifest: %d rows" % len(fresh))
    return 0


if __name__ == "__main__":
    sys.exit(main())
