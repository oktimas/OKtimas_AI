# -*- coding: utf-8 -*-
"""Galaxy clone worker — 583 repos ko resumable tareeqe se "clone" karta hai.

Zameeni haqeeqat (2026-12-16, measured):
  * C:/D: par jagah nahi aur Hassan ne mana kiya.
  * Cloud drives (S:, G:, T: ...) par `git clone` TOOT ta hai (CloudStore
    atomic-lock support nahi karti) — is liye wahan **source snapshot**
    (codeload tarball) rakhte hain: poora upstream source, `.git` ke baghair.
  * Local NTFS drive par asli `git clone --depth 1` chalta hai.

Is liye worker do method support karta hai:
    method=git      -> <root>\\<owner>__<repo>\\.git  (history shallow)
    method=tarball  -> <root>\\<owner>__<repo>.tar.gz (source snapshot + sha256)

State: data/galaxy/clones.json (resumable — dobara chalane par skip).
Usage:
    python -m scripts.galaxy.clone --status
    python -m scripts.galaxy.clone --limit 20                    # cloud/snapshot
    python -m scripts.galaxy.clone --method git --limit 20       # local drive
    python -m scripts.galaxy.clone --only 1 2 3
    python -m scripts.galaxy.clone --extract 1                   # tarball kholo
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

DATA = os.path.join(BASE, "data", "galaxy")
STATE_PATH = os.path.join(DATA, "clones.json")
META_PATH = os.path.join(DATA, "meta.json")
MANIFEST_PATH = os.path.join(DATA, "manifest.json")
UA = "OKTIMAS-Galaxy/1.0"

DEFAULT_ROOT = os.environ.get("OKTIMAS_GALAXY_CLONES", r"S:\OKTIMAS_GALAXY\repos")

# Hassan ka hukam: kaam 15 GB wale gdrive drives me karo. Cloud drives pehle,
# D:/F: sirf fallback (system/kaam ki drives).
ROOT_CANDIDATES = [
    r"S:\OKTIMAS_GALAXY\repos",
    r"T:\OKTIMAS_GALAXY\repos",
    r"U:\OKTIMAS_GALAXY\repos",
    r"V:\OKTIMAS_GALAXY\repos",
    r"W:\OKTIMAS_GALAXY\repos",
    r"X:\OKTIMAS_GALAXY\repos",
    r"Y:\OKTIMAS_GALAXY\repos",
    r"Z:\OKTIMAS_GALAXY\repos",
    r"G:\OKTIMAS_GALAXY\repos",
    r"H:\OKTIMAS_GALAXY\repos",
    r"I:\OKTIMAS_GALAXY\repos",
    r"J:\OKTIMAS_GALAXY\repos",
    r"K:\OKTIMAS_GALAXY\repos",
    r"L:\OKTIMAS_GALAXY\repos",
    r"M:\OKTIMAS_GALAXY\repos",
    r"Q:\OKTIMAS_GALAXY\repos",
    r"D:\OKTIMAS_GALAXY\repos",
    r"F:\OKTIMAS_GALAXY\repos",
]
EXISTING_ROOTS = [
    r"F:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS_905", r"F:\OKTIMAS_REPOS_911",
    r"F:\OKTIMAS_REPOS_948", r"F:\OKTIMAS_REPOS_W948", r"F:\OKTIMAS_REPOS_650B",
    r"F:\OKTIMAS_REPOS_W650C", r"F:\OKTIMAS_REPOS_650D", r"F:\AGENT_REPOS",
    r"F:\OKTIMAS_EMPIRE", r"F:\OKTIMAS_FROM_C",
    r"D:\OKTIMAS_GALAXY\repos", r"F:\OKTIMAS_GALAXY\repos",
    r"S:\OKTIMAS_GALAXY\repos", r"G:\OKTIMAS_GALAXY\repos",
    os.path.join(BASE, "repos"), os.path.join(BASE, "external"),
    os.path.join(BASE, "external_clones"), os.path.join(BASE, "vendor"),
]
MIN_FREE_MB = 200

# Cloud snapshot ke liye practical hadd: is se bari repos asli disk maangti hain
# (KDE/GNOME/AOSP jaise monorepos). Ye skip nahi — "too-big" mark hoti hain aur
# jab local disk mile to `--method git` se utarti hain.
MAX_CLOUD_KB = int(os.environ.get("OKTIMAS_GALAXY_MAX_KB", "250000"))

_lock = threading.Lock()


def _load(path: str, default):
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:  # noqa: BLE001
            return default
    return default


def _save_state(state: dict) -> None:
    os.makedirs(DATA, exist_ok=True)
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, STATE_PATH)


def _free_mb(path: str) -> int:
    """Drive ka free space (MB) — cloud mounts par shutil kabhi fail karta hai.

    Is liye pehle Windows API (GetDiskFreeSpaceExW), phir shutil fallback.
    """
    drive = os.path.splitdrive(os.path.abspath(path))[0] + os.sep
    try:
        import ctypes

        free = ctypes.c_ulonglong(0)
        total = ctypes.c_ulonglong(0)
        if ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                ctypes.c_wchar_p(drive), ctypes.byref(free),
                ctypes.byref(total), None):
            return int(free.value / (1024 * 1024))
    except Exception:  # noqa: BLE001
        pass
    try:
        return int(shutil.disk_usage(drive).free / (1024 * 1024))
    except Exception:  # noqa: BLE001
        return 0


def resync_paths(entries: list[dict], state: dict) -> dict:
    """Har row ka path wahan set karo jahan file ASAL me mojood hai.

    Performance: cloud drives par per-file stat bohat slow hai — is liye har
    root ki directory ek dafa list karke map bana lete hain.
    """
    repos = state.setdefault("repos", {})
    found: dict[str, str] = {}
    scanned_roots = 0
    for root in _all_roots():
        try:
            if not os.path.isdir(root):
                continue
            scanned_roots += 1
            for name in os.listdir(root):
                slug = name[:-7] if name.endswith(".tar.gz") else name
                if slug not in found:
                    found[slug] = os.path.join(root, name)
        except Exception:  # noqa: BLE001 — mount gayaab = skip
            continue

    online = missing = fixed = 0
    for entry in entries:
        key = str(entry["id"])
        row = repos.setdefault(key, {})
        row.setdefault("name", entry["name"])
        row.setdefault("slug", entry["slug"])
        path = row.get("path") or ""
        if path and os.path.exists(path):
            online += 1
            continue
        hit = found.get(entry["slug"])
        if hit:
            row["path"] = hit
            row["method"] = row.get("method") or (
                "tarball-snapshot" if hit.endswith(".tar.gz") else "git")
            row.pop("status", None)
            row.pop("reason", None)
            fixed += 1
            online += 1
        else:
            if row.get("path"):
                row["status"] = "offline"
            missing += 1
    return {"online": online, "missing": missing, "relinked": fixed,
            "roots_scanned": scanned_roots, "slugs_found": len(found)}


def _cloud_roots() -> list[str]:
    """Har mounted drive par galaxy root — 15 GB wale gdrive drives.

    C:/D: (system + Hassan ka kaam) aur F: (bhar gaya) chhod kar baqi drives
    ko snapshot storage ke liye use karte hain.
    """
    roots: list[str] = []
    try:
        drives = os.listdrives()
    except AttributeError:  # purane Python
        drives = [f"{c}:\\" for c in "GHIJKLMNOPQRSTUVWXYZ" if os.path.exists(f"{c}:\\")]
    for drive in drives:
        letter = drive.rstrip("\\").rstrip(":")
        if letter.upper() in ("C", "D", "F"):
            continue
        if _free_mb(drive) < 2000:
            continue
        roots.append(os.path.join(drive, "OKTIMAS_GALAXY", "repos"))
    return roots


def _all_roots() -> list[str]:
    """ROOT_CANDIDATES + dynamically discovered cloud drives (no duplicates)."""
    out: list[str] = []
    for r in ROOT_CANDIDATES + _cloud_roots():
        if r not in out:
            out.append(r)
    return out


def _pick_root() -> str:
    """Sab se behtar available root — mount gayab ho to agla chuno."""
    env = os.environ.get("OKTIMAS_GALAXY_CLONES", "").strip()
    if env and _free_mb(env) > 4000:
        return env
    roots = [r for r in _all_roots()
             if os.path.exists(os.path.splitdrive(r)[0] + os.sep)]
    for cand in roots:
        if _free_mb(cand) > 4000 and cand not in (r"D:\OKTIMAS_GALAXY\repos",):
            return cand
    for cand in roots:
        if _free_mb(cand) > 500:
            return cand
    return roots[0] if roots else DEFAULT_ROOT


def place_root(size_kb: int) -> str:
    """Repo ke liye woh root chuno jahan uski jagah ho (multi-drive spread).

    Sab 15 GB drives barabar use hoti hain — pehli jisme free space kaafi ho.
    """
    need_mb = max(64, int(size_kb * 0.7 / 1024))
    env = os.environ.get("OKTIMAS_GALAXY_CLONES", "").strip()
    roots = ([env] if env else []) + _all_roots()
    seen: set[str] = set()
    best, best_free = "", -1
    for root in roots:
        if root in seen:
            continue
        seen.add(root)
        drive = os.path.splitdrive(root)[0] + os.sep
        if not os.path.exists(drive):
            continue
        free = _free_mb(drive)
        if free > need_mb + 500:
            return root
        if free > best_free:
            best, best_free = root, free
    return best or _pick_root()


def scan_existing(entries: list[dict], state: dict) -> int:
    """Pehle se maujood clones ko state me link karo (F: aur project dirs)."""
    found = 0
    repos = state.setdefault("repos", {})
    for entry in entries:
        key = str(entry["id"])
        if (repos.get(key) or {}).get("path"):
            continue
        slug = entry["slug"]
        for root in EXISTING_ROOTS:
            cand = os.path.join(root, slug)
            if os.path.isdir(cand) and os.listdir(cand):
                repos[key] = {"path": cand, "method": "existing-local",
                              "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                              "bytes": 0, "note": "pehle se local clone"}
                found += 1
                break
    return found


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _candidate_archives(entry: dict, meta: dict) -> list[tuple[str, str]]:
    """Host ke hisaab se source-snapshot URL candidates.

    GitHub -> codeload; GitLab (gitlab.com, gitlab.gnome.org, framagit,
    gitlab.alpinelinux.org ...) -> /-/archive ya API; codeberg -> Gitea API;
    sr.ht -> /archive; suckless/savannah -> snapshot endpoint.
    """
    import urllib.parse

    url = entry.get("url") or ""
    owner, repo = entry.get("owner") or "", entry.get("repo") or ""
    branch = (meta.get("default_branch") or "main")
    refs = [branch, "main", "master", "HEAD"]
    out: list[tuple[str, str]] = []

    if "github.com" in url and owner and repo:
        for ref in refs:
            out.append((f"https://codeload.github.com/{owner}/{repo}/tar.gz/refs/heads/{ref}",
                        f"github:{ref}"))
    elif "gitlab" in url or "framagit.org" in url:
        host = url.split("//", 1)[1].split("/", 1)[0]
        path = url.split("//", 1)[1].split("/", 1)[1].strip("/").removesuffix(".git")
        enc = urllib.parse.quote(path, safe="")
        for ref in refs:
            out.append((f"https://{host}/api/v4/projects/{enc}/repository/archive.tar.gz?sha={ref}",
                        f"gitlab:{ref}"))
            out.append((f"https://{host}/{path}/-/archive/{ref}/{repo or 'repo'}-{ref}.tar.gz",
                        f"gitlab-web:{ref}"))
    elif "codeberg.org" in url and owner and repo:
        for ref in refs:
            out.append((f"https://codeberg.org/api/v1/repos/{owner}/{repo}/archive/{ref}.tar.gz",
                        f"codeberg:{ref}"))
    elif "git.sr.ht" in url or "hg.sr.ht" in url:
        base = "/".join(url.split("//", 1)[1].split("/")[:3])
        for ref in refs:
            out.append((f"https://{base}/archive/{ref}.tar.gz", f"srh:{ref}"))
    elif "git.suckless.org" in url:
        name = url.rstrip("/").split("/")[-1].removesuffix(".git")
        for ref in ("master", "HEAD"):
            out.append((f"https://git.suckless.org/{name}/snapshot/{name}-{ref}.tar.gz",
                        f"suckless:{ref}"))
    elif "git.savannah.gnu.org" in url:
        proj = url.split("cgit/")[-1].split("/")[0].removesuffix(".git")
        for ref in refs:
            out.append((f"https://git.savannah.gnu.org/cgit/{proj}.git/snapshot/{proj}-{ref}.tar.gz",
                        f"savannah:{ref}"))
    elif "repo.palemoon.org" in url or "gitea." in url:
        host = url.split("//", 1)[1].split("/", 1)[0]
        for ref in refs:
            out.append((f"https://{host}/api/v1/repos/{owner}/{repo}/archive/{ref}.tar.gz",
                        f"gitea:{ref}"))
    elif "hg-edge.mozilla.org" in url or "hg.mozilla.org" in url:
        out.append(("https://hg.mozilla.org/comm-central/archive/tip.tar.gz", "hg:tip"))
    return out


def fetch_tarball(entry: dict, meta: dict, root: str) -> dict:
    slug = entry["slug"]
    out = os.path.join(root, slug + ".tar.gz")
    os.makedirs(root, exist_ok=True)
    if _free_mb(root) < MIN_FREE_MB:
        return {"status": "no-space", "reason": f"free<{MIN_FREE_MB}MB"}
    size_kb = int(meta.get("size_kb") or 0)
    if size_kb > MAX_CLOUD_KB:
        return {"status": "too-big", "reason": f"{size_kb}KB > {MAX_CLOUD_KB}KB (local disk chahiye)"}
    candidates = _candidate_archives(entry, meta)
    if not candidates:
        return {"status": "skipped", "reason": "host snapshot support nahi (manual)"}
    last = ""
    for url, label in candidates:
        tmp = out + ".part"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as resp, open(tmp, "wb") as fh:
                shutil.copyfileobj(resp, fh)
            size = os.path.getsize(tmp)
            if size < 500:
                raise ValueError("suspiciously small archive")
            os.replace(tmp, out)
            return {"status": "cloned", "path": out, "method": "tarball-snapshot",
                    "ref": label, "bytes": size, "sha256": _sha256(out),
                    "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
        except urllib.error.HTTPError as exc:
            last = f"{label}:HTTP{exc.code}"
            _cleanup(tmp)
            continue
        except Exception as exc:  # noqa: BLE001
            last = f"{label}:{type(exc).__name__}"
            _cleanup(tmp)
            continue
    return {"status": "failed", "reason": last or "unknown"}


def _cleanup(path: str) -> None:
    if os.path.isfile(path):
        try:
            os.remove(path)
        except OSError:
            pass


def fetch_git(entry: dict, meta: dict, root: str) -> dict:
    import subprocess

    slug = entry["slug"]
    dest = os.path.join(root, slug)
    os.makedirs(root, exist_ok=True)
    if _free_mb(root) < MIN_FREE_MB:
        return {"status": "no-space", "reason": f"free<{MIN_FREE_MB}MB"}
    if os.path.isdir(os.path.join(dest, ".git")):
        return {"status": "cloned", "path": dest, "method": "git",
                "bytes": 0, "note": "already present"}
    url = f"https://github.com/{entry['owner']}/{entry['repo']}.git"
    try:
        proc = subprocess.run(["git", "clone", "--depth", "1", "--single-branch",
                               "--quiet", url, dest], capture_output=True,
                              text=True, timeout=900, encoding="utf-8", errors="replace")
    except Exception as exc:  # noqa: BLE001
        return {"status": "failed", "reason": f"{type(exc).__name__}: {exc}"[:180]}
    if proc.returncode != 0:
        return {"status": "failed", "reason": (proc.stderr or "")[-180:]}
    return {"status": "cloned", "path": dest, "method": "git", "bytes": 0,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}


def extract(rid: int) -> dict:
    """Tarball snapshot ko folder me kholo (on demand)."""
    import tarfile

    state = _load(STATE_PATH, {})
    row = (state.get("repos") or {}).get(str(rid)) or {}
    path = row.get("path") or ""
    if not path.lower().endswith(".tar.gz") or not os.path.isfile(path):
        return {"error": f"id {rid} ka tarball nahi mila", "row": row}
    out_dir = path[:-7]
    if os.path.isdir(out_dir) and os.listdir(out_dir):
        return {"status": "exists", "path": out_dir}
    os.makedirs(out_dir, exist_ok=True)
    with tarfile.open(path, "r:gz") as tf:
        members = tf.getmembers()
        top = members[0].name.split("/")[0] if members else ""
        for m in members:
            rel = m.name[len(top) + 1:] if m.name.startswith(top + "/") else None
            if not rel:
                continue
            m.name = rel
            tf.extract(m, out_dir, filter="data")
    return {"status": "extracted", "path": out_dir}


def select(entries: list[dict], meta: dict, state: dict, limit: int,
           only: set[int] | None) -> list[dict]:
    repos = state.setdefault("repos", {})
    todo = []
    for e in entries:
        key = str(e["id"])
        if only and e["id"] not in only:
            continue
        cur = repos.get(key) or {}
        if cur.get("status") in ("cloned", "exists", "too-big", "no-space") or cur.get("path"):
            continue
        if cur.get("attempts", 0) >= 3:
            continue
        todo.append(e)
    todo.sort(key=lambda e: ((meta.get(str(e["id"])) or {}).get("size_kb") or 999999))
    return todo[:limit] if limit else todo


def main(argv: list[str]) -> int:
    from scripts.galaxy import manifest as mf

    entries = [r for r in mf.load_entries() if r["kind"] == "repo"]
    meta = _load(META_PATH, {})
    state = _load(STATE_PATH, {"repos": {}})
    state["total"] = len(entries)
    root = ""
    for i, a in enumerate(argv):
        if a == "--root" and i + 1 < len(argv):
            root = argv[i + 1]
    if not root:
        root = "auto"  # multi-drive spread (15 GB gdrive drives)

    if "--extract" in argv:
        rid = int(argv[argv.index("--extract") + 1])
        print(extract(rid))
        return 0

    linked = scan_existing(entries, state)
    if "--resync" in argv:
        info = resync_paths(entries, state)
        state["summary"] = _summary(entries, state)
        _save_state(state)
        print(f"resync: online {info['online']} | missing {info['missing']} | "
              f"relinked {info['relinked']} | summary {state['summary']}")
        return 0
    total = len(entries)
    have = sum(1 for k in state["repos"] if (state["repos"][k] or {}).get("path"))
    if "--status" in argv or "--scan" in argv:
        _save_state(state)
        by_method: dict[str, int] = {}
        for v in state["repos"].values():
            by_method[v.get("method", "?")] = by_method.get(v.get("method", "?"), 0) + 1
        print(f"repos total     : {total}")
        print(f"already present : {have} (linked {linked} is run)")
        print(f"methods         : {by_method}")
        print(f"root            : {root if root != 'auto' else 'auto (' + ', '.join(_all_roots()[:4]) + ' ...)'} "
              f"(free {_free_mb(root if root != 'auto' else _pick_root())} MB)")
        return 0

    method = "tarball"
    if "--method" in argv:
        method = argv[argv.index("--method") + 1]
    limit = 0
    if "--limit" in argv:
        limit = int(argv[argv.index("--limit") + 1])
    only = None
    if "--only" in argv:
        only = {int(x) for x in argv[argv.index("--only") + 1:] if x.isdigit()}

    if "--rehydrate" in argv:
        # Cloud mount gayab ho gaya: jo snapshots recorded hain magar file
        # mojood nahi, unhe current root par dobara utaro.
        by_id = {e["id"]: e for e in entries}
        missing = [by_id[int(k)] for k, v in (state.get("repos") or {}).items()
                   if k.isdigit() and int(k) in by_id and v.get("path")
                   and not os.path.exists(v["path"])]
        if only:
            missing = [e for e in missing if e["id"] in only]
        missing.sort(key=lambda e: ((meta.get(str(e["id"])) or {}).get("size_kb") or 999999))
        todo = missing[:limit] if limit else missing
        print(f"rehydrate: {len(todo)} snapshots -> {root} (free {_free_mb(root)} MB)", flush=True)
        return _run_batch(todo, meta, state, root, method)

    todo = select(entries, meta, state, limit, only)
    print(f"to clone: {len(todo)} (method {method}, root {root}, free {_free_mb(root)} MB)",
          flush=True)
    return _run_batch(todo, meta, state, root, method)


def _run_batch(todo: list[dict], meta: dict, state: dict, root: str, method: str) -> int:
    """Ek batch clone karo + state save karo (shared by normal/rehydrate)."""
    done = [0]

    def work(entry: dict) -> tuple[int, dict]:
        m = meta.get(str(entry["id"])) or {}
        # "auto" = multi-drive: har repo ke liye woh 15 GB drive chuno jahan jagah ho
        target = place_root(int(m.get("size_kb") or 0)) if root == "auto" else root
        res = fetch_git(entry, m, target) if method == "git" else fetch_tarball(entry, m, target)
        with _lock:
            row = state["repos"].setdefault(str(entry["id"]), {})
            row.update(res)
            final = res.get("status") in ("cloned", "too-big", "no-space")
            row["attempts"] = int(row.get("attempts", 0)) + (0 if final else 1)
            row["name"] = entry["name"]
            row["slug"] = entry["slug"]
            done[0] += 1
            if done[0] % 5 == 0:
                state["summary"] = _summary(entries_from_state(state), state)
                _save_state(state)
            tag = res.get("status")
            print(f"  [{done[0]}/{len(todo)}] #{entry['id']} {entry['name']}: {tag}"
                  + (f" ({(res.get('bytes') or 0)/1024:.0f} KB)" if tag == "cloned" else
                     f" {res.get('reason', '')[:60]}"), flush=True)
        return entry["id"], res

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(work, todo))

    state["summary"] = _summary(entries_from_state(state), state)
    state["last_run"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    _save_state(state)
    s = state["summary"]
    print(f"\nsummary: cloned {s['cloned']}/{s['total']} | failed {s['failed']} | "
          f"pending {s['pending']} | bytes {s['bytes']/1024/1024:.1f} MB")
    return 0


def entries_from_state(state: dict) -> list[dict]:
    """_summary ko entries chahiye — state se hi kaafi hai (id list)."""
    return [{"id": int(k)} for k in (state.get("repos") or {}) if k.isdigit()]


def _summary(entries: list[dict], state: dict) -> dict:
    repos = state.get("repos") or {}
    total = int(state.get("total") or len(entries) or len(repos))
    cloned = failed = offline = 0
    nbytes = 0
    for e in entries:
        row = repos.get(str(e["id"])) or {}
        path = row.get("path") or ""
        if path and os.path.exists(path):
            cloned += 1
            nbytes += int(row.get("bytes") or 0)
        elif path:
            offline += 1
        elif row.get("status") in ("failed", "no-space", "too-big") or row.get("attempts", 0) >= 3:
            failed += 1
    return {"total": total, "cloned": cloned, "offline": offline, "failed": failed,
            "pending": max(0, total - cloned - offline - failed), "bytes": nbytes,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
