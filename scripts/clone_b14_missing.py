# -*- coding: utf-8 -*-
"""Clone the missing Batch-14 repos to F: (journaled, disk-guarded).

Kyun
    600-list ke 338 rows ka clone hi nahi hai — is liye unhe classify ya adapt
    karna mumkin nahi. `integrate_repo.py` cards bhi likhta hai (shared file,
    doosre sessions se takrao). Ye script sirf **clone** karta hai aur apni
    journal rakhta hai; cards baad me `rebuild_cards_from_clones.py` banata hai.

Safety
    * `--depth 1 --single-branch --filter=blob:none` (sasta partial clone)
    * free-space guard (default: 3 GB se kam ho to ruk jao)
    * har repo ka nateeja journal me turant (crash-safe, resumable)
    * koi delete nahi, koi overwrite nahi (existing dir skip)

Usage
  python scripts/clone_b14_missing.py --check
  python scripts/clone_b14_missing.py --min-free-gb 3 --timeout 300
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from batch14_license_check import rows as list_rows  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
REBUILD = os.path.join(ROOT, "brain", "data", "repo_cards.rebuild.json")
LINKS = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")
JOURNAL = os.path.join(ROOT, "docs", "b14_clone_journal_2026-12-10.jsonl")
# Clone roots in priority order. 2026-12-15: C:/D:/F: bhar gaye, user ne kaha
# "jahan jaga mile wahan kaam karo" — G,T,U,V,W,X,Y,Z (~15 GB each) use hote hain.
# Clone roots in priority order. 2026-12-19: drives keep changing letters
# (G..Z attached/detached). Is liye har baar auto-detect: jo bhi drive par
# OKTIMAS_REPOS folder ho (ya writable ho) use karo — order free space ke hisab se.
def _plausible_free(value):
    """Sanity: 1 PB 'free' wala drive asli storage nahi (S: virtual/mapped tha)."""
    return 0.0 < value < 100_000.0


def _discover_roots():
    import string
    roots = []
    for letter in string.ascii_uppercase:
        if letter == "S":          # 2026-12-19: S: = 1 PB virtual drive, clones fail
            continue
        base = "%s:\\" % letter
        if not os.path.isdir(base):
            continue
        repo_dir = os.path.join(base, "OKTIMAS_REPOS")
        if os.path.isdir(repo_dir):
            roots.append(repo_dir)
    return roots


DEST_ROOTS = _discover_roots()
_FREE_CACHE = {}
_EXISTING_INDEX = [None]


def _dir_name(slug):
    owner, _, repo = slug.partition("/")
    return ("%s__%s" % (owner, repo)).lower()


def pick_dest(exclude=()):
    """Sab se zyada free space wala root (excluded roots chhod kar)."""
    best, best_free = "", -1.0
    for root in DEST_ROOTS:
        if root in exclude:
            continue
        drive = os.path.splitdrive(root)[0] + "\\"
        if not os.path.isdir(drive):
            continue
        free = free_gb(drive)
        if free > best_free:
            best, best_free = root, free
    return best


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def load_journal():
    out = {}
    if not os.path.exists(JOURNAL):
        return out
    with open(JOURNAL, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            out[rec.get("num")] = rec
    return out


def free_gb(path):
    """Free GB with a 30s cache — kuch drives par disk_usage seconds leta hai."""
    drive = (os.path.splitdrive(path)[0] + "\\") if path else ""
    now = time.time()
    cached = _FREE_CACHE.get(drive)
    if cached and now - cached[0] < 30:
        return cached[1]
    try:
        value = shutil.disk_usage(drive).free / (1024 ** 3) if drive else 0.0
    except Exception:  # noqa: BLE001
        value = 0.0
    if not (0.0 < value < 100_000.0):
        value = 0.0
    _FREE_CACHE[drive] = (now, value)
    return value


def existing_index():
    """Ek baar har root se dir names padho -> slug dir name ka set."""
    if _EXISTING_INDEX[0] is not None:
        return _EXISTING_INDEX[0]
    names = set()
    for root in DEST_ROOTS + [r"D:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS",
                              r"E:\OKTIMAS_REPOS"]:
        try:
            for name in os.listdir(root):
                if "__" in name:
                    names.add(name.lower())
        except OSError:
            continue
    _EXISTING_INDEX[0] = names
    return names


def existing(slug):
    return _dir_name(slug) in existing_index()


def clone(slug, timeout):
    owner, _, repo = slug.partition("/")
    root = pick_dest()
    if not root:
        return False, "no writable clone root", "", 0.0
    target = os.path.join(root, "%s__%s" % (owner, repo))
    if os.path.isdir(target):
        return True, "exists", target, 0.0
    os.makedirs(root, exist_ok=True)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo")
    cmd = ["git", "clone", "--depth", "1", "--single-branch",
           "--filter=blob:none", "https://github.com/%s.git" % slug, target]
    t0 = time.time()
    try:
        # NOTE: capture_output KABHI nahi — git ke child (git-remote-https) pipe
        # khula rakhte hain aur subprocess timeout fire hi nahi hota (yehi wajah
        # thi ke 35 min tak journal khali raha). DEVNULL se timeout reliable hai.
        proc = subprocess.run(cmd, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL,
                              timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return False, "timeout", target, time.time() - t0
    elapsed = time.time() - t0
    if proc.returncode != 0:
        return False, "git exit %d" % proc.returncode, target, elapsed
    return True, "cloned", target, elapsed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--min-free-gb", type=float, default=3.0)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dest", default="",
                    help="semicolon-separated clone roots; khali = G..Y auto")
    args = ap.parse_args()
    if args.dest:
        DEST_ROOTS.clear()
        DEST_ROOTS.extend([r for r in args.dest.split(";") if r.strip()])

    dead = {r["num"] for r in load(LINKS, []) if r.get("status") == 404}
    cards = load(CARDS, {})
    rebuilt = load(REBUILD, {})
    best = rebuilt if len(rebuilt) > len(cards) else cards
    have = {k.lower() for k, v in best.items() if v.get("present")}
    journal = load_journal()

    todo = []
    for num, repo in list_rows():
        if num in dead:
            continue
        if num in journal and journal[num].get("ok"):
            continue          # pehle successful clone — dobara nahi
        if repo.lower() in have or existing(repo):
            continue
        todo.append((num, repo))
    if args.limit:
        todo = todo[: args.limit]
    _root = pick_dest() or (DEST_ROOTS[0] if DEST_ROOTS else "")
    print("to clone: %d | roots: %s | best free %.2f GB"
          % (len(todo), ", ".join(DEST_ROOTS), free_gb(_root)), flush=True)
    if args.check:
        for num, repo in todo[:25]:
            print("  %3d %s" % (num, repo))
        return 0

    ok = fail = skipped = 0
    with open(JOURNAL, "a", encoding="utf-8") as jh:
        for i, (num, repo) in enumerate(todo, 1):
            root = pick_dest()
            free = free_gb(root) if root else 0.0
            if not root or free < args.min_free_gb:
                print("free space %.2f GB < %.2f GB (root=%s) -> stop"
                      % (free, args.min_free_gb, root or "-"), flush=True)
                break
            success, note, target, elapsed = clone(repo, args.timeout)
            rec = {"num": num, "repo": repo, "ok": success, "note": note,
                   "path": target if success else "",
                   "root": os.path.dirname(target) if target else "",
                   "seconds": round(elapsed, 1),
                   "free_gb": round(free, 2),
                   "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
            jh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            jh.flush()
            if success:
                ok += 1
            elif note == "exists":
                skipped += 1
            else:
                fail += 1
            if i % 10 == 0 or i == len(todo):
                print("[%d/%d] ok=%d fail=%d skipped=%d free=%.2f GB (%)  %s"
                      % (i, len(todo), ok, fail, skipped,
                         free_gb(pick_dest() or DEST_ROOTS[0]), repo),
                      flush=True)
    print("done: ok=%d fail=%d skipped=%d" % (ok, fail, skipped))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
