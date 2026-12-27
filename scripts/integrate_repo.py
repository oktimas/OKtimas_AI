# -*- coding: utf-8 -*-
"""Integrate repos into OKTIMAS one-by-one: clone (if space) -> verify -> card.

Usage
  python scripts/integrate_repo.py --slug owner/repo [--slug ...]
  python scripts/integrate_repo.py --worklist docs/repo_queue_parts/missing_everything_2026-12-08.txt --limit 20
  python scripts/integrate_repo.py --worklist ... --limit 20 --no-clone

What it does (all evidence, no guessing)
  1. shallow partial clone into D:\\OKTIMAS_REPOS\\<owner>__<repo>
     (--depth 1 --single-branch --filter=blob:none) jab drive par >=1.2 GB ho
  2. scan the working tree: languages, manifests/entry points, test dirs,
     LICENSE -> SPDX, size, HEAD commit
  3. upsert brain/data/repo_cards.json
  4. queue update: status CLONED_VERIFIED_CARD (clone ok) / CARD_ONLY_DISK_BLOCKED
  5. append one line to docs/REPO_CARD_LOG.md
"""
import argparse
import json
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
import threading
import time
from collections import Counter

socket.setdefaulttimeout(12)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Shared, honest licence classifier (single source of truth). Fallback: agar
# brain package import na ho to local patterns (purana behaviour, magar sirf
# emergency ke liye).
try:
    from brain.license_detect import classify as _classify
except Exception:  # noqa: BLE001 - script must still run standalone
    def _classify(text):
        for spdx, pattern in LIC_PAT:
            if re.search(pattern, text, re.IGNORECASE):
                return spdx
        return ""

DEFAULT_ROOTS = r"D:\OKTIMAS_REPOS;F:\OKTIMAS_REPOS"
CLONE_ROOTS = [p for p in os.environ.get("OKTIMAS_CLONE_ROOTS", DEFAULT_ROOTS).split(";") if p.strip()]
D_ROOT = CLONE_ROOTS[0]
QUEUE = os.path.join(ROOT, "docs", "oktimas_repo_queue.json")
LOG = os.path.join(ROOT, "docs", "REPO_CARD_LOG.md")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
MIN_FREE_GB = float(os.environ.get("OKTIMAS_MIN_FREE_GB", "1.2"))

MANIFESTS = ["pyproject.toml", "setup.py", "setup.cfg", "package.json",
             "go.mod", "Cargo.toml", "pom.xml", "build.gradle",
             "composer.json", "Gemfile", "Dockerfile", "docker-compose.yml",
             "Makefile", "CMakeLists.txt"]
TEST_DIRS = ["tests", "test", "spec", "__tests__", "t"]
EXT_LANG = {".py": "python", ".js": "javascript", ".ts": "typescript",
            ".tsx": "typescript", ".jsx": "javascript", ".go": "go",
            ".rs": "rust", ".java": "java", ".rb": "ruby", ".php": "php",
            ".c": "c", ".h": "c", ".cpp": "cpp", ".hpp": "cpp",
            ".cs": "csharp", ".kt": "kotlin", ".swift": "swift",
            ".sql": "sql", ".sh": "shell", ".html": "html"}

LIC_PAT = [
    ("AGPL-3.0", r"GNU AFFERO GENERAL PUBLIC LICENSE"),
    ("LGPL-3.0", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 3"),
    ("LGPL-2.1", r"GNU LESSER GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 2\.1"),
    ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 3"),
    ("GPL-2.0", r"GNU GENERAL PUBLIC LICENSE[\s\S]{0,200}Version 2"),
    ("Apache-2.0", r"Apache License[\s\S]{0,80}Version 2\.0"),
    ("MPL-2.0", r"Mozilla Public License[\s\S]{0,80}(Version )?2\.0"),
    ("MIT", r"Permission is hereby granted, free of charge"),
    ("BSD-3-Clause", r"Redistribution and use in source and binary forms[\s\S]{0,400}Neither the name"),
    ("BSD-2-Clause", r"Redistribution and use in source and binary forms"),
    ("ISC", r"Permission to use, copy, modify, and(\s*or)? distribute this software"),
    ("Unlicense", r"This is free and unencumbered software released into the public domain"),
    ("CC0-1.0", r"CC0 1\.0 Universal"),
    ("CC-BY-4.0", r"Creative Commons Attribution 4\.0"),
    ("EPL-2.0", r"Eclipse Public License - v 2\.0"),
]


def free_gb(path=None):
    try:
        return shutil.disk_usage(path or D_ROOT).free / (1024 ** 3)
    except Exception:
        return 0.0


def pick_root():
    """First configured root with enough free space (order = user preference)."""
    for root in CLONE_ROOTS:
        drive = os.path.splitdrive(root)[0] + "\\"
        if not os.path.isdir(drive):
            continue
        if free_gb(drive) >= MIN_FREE_GB:
            return root
    return ""


def clone_ready(path):
    """A clone counts only when it has files AND a readable HEAD (not mid-clone)."""
    if not os.path.isdir(path):
        return False
    files = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        files += len(filenames)
        if files:
            break
    if not files:
        return False
    git_dir = os.path.join(path, ".git")
    if not os.path.isdir(git_dir):
        return True              # source tree present (git history trimmed)
    try:
        head = open(os.path.join(git_dir, "HEAD"), encoding="utf-8").read().strip()
    except Exception:
        return False
    if head.startswith("ref:"):
        ref = head.split(" ", 1)[1].strip()
        if os.path.exists(os.path.join(git_dir, *ref.split("/"))):
            return True
        try:
            packed = open(os.path.join(git_dir, "packed-refs"), encoding="utf-8").read()
            return ref in packed
        except Exception:
            return False
    return bool(head)


def existing_clone(slug):
    owner, _, repo = slug.partition("/")
    name = "%s__%s" % (owner, repo)
    for root in CLONE_ROOTS:
        path = os.path.join(root, name)
        if os.path.isdir(path):
            return path
    return ""


def _rmtree_force(path):
    """Remove a folder even when .git files are read-only (Windows)."""
    def onerror(func, p, _exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except Exception:
            pass
    shutil.rmtree(path, onerror=onerror)


def clone(slug, target):
    url = "https://github.com/" + slug + ".git"
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="echo")
    cmd = ["git", "clone", "--depth", "1", "--single-branch",
           "--filter=blob:none", url, target]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=90, env=env)
    except subprocess.TimeoutExpired:
        _rmtree_force(target)   # no half-clone left behind
        return False, "clone timeout"
    if p.returncode != 0:
        _rmtree_force(target)   # no half-clone left behind
        return False, (p.stderr or "").strip().splitlines()[-1][:160] if p.stderr else "clone failed"
    return True, "%.1fs" % (time.time() - t0)


def detect_license(root):
    """Classify the clone's licence file with the shared honest classifier.

    `brain.license_detect` use hota hai (2026-12-10 fix): purana local LIC_PAT
    MPL-2.0 ko GPL-3.0 aur BSD-3 ko BSD-2 padhta tha.
    """
    for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md",
                 "LICENCE", "LICENSE-MIT", "LICENSE-APACHE"):
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            continue
        try:
            text = open(path, encoding="utf-8", errors="replace").read(12000)
        except Exception:
            continue
        spdx = _classify(text)
        return {"spdx": spdx or "unrecognised", "file": name}
    return {"spdx": "no_license_file", "file": ""}


META_ROOT = os.environ.get("OKTIMAS_META_ROOT", r"D:\OKTIMAS_REPOS_META")
META_SAVE = os.environ.get("OKTIMAS_META_SAVE", "0") == "1"


def fetch_metadata(slug):
    """Clone blocked -> fetch the tiny files that prove what the repo is.

    Files are SAVED under D:\\OKTIMAS_REPOS_META\\<owner>__<repo>\\ so the agent
    has local, verified evidence even without the full source tree.
    Honest card: `present: False`, `metadata_only: True`.
    """
    import urllib.error
    import urllib.request

    def get(url):
        req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                return resp.read(20000).decode("utf-8", "replace")
        except urllib.error.HTTPError:
            return ""
        except Exception:
            return ""

    META_MANIFESTS = ["pyproject.toml", "setup.py", "package.json", "go.mod",
                      "Cargo.toml", "pom.xml", "composer.json", "Gemfile",
                      "Dockerfile", "Makefile"]

    owner, _, repo = slug.partition("/")
    out_dir = os.path.join(META_ROOT, "%s__%s" % (owner, repo))
    saved = {}
    license_info = {"spdx": "unknown", "file": ""}
    entry_points = []
    readme_bytes = 0
    # pick the real default branch with ONE probe instead of trying both blindly
    branch = "main"
    readme_probe = get("https://raw.githubusercontent.com/%s/%s/README.md" % (slug, branch))
    if not readme_probe:
        branch = "master"
        readme_probe = get("https://raw.githubusercontent.com/%s/%s/README.md" % (slug, branch))
    if not readme_probe:
        # no README on either branch: cheap 1-request existence check, then bail
        if not get("https://raw.githubusercontent.com/%s/%s/LICENSE" % (slug, branch)):
            return {"metadata_only": True, "license": {"spdx": "unknown", "file": ""},
                    "entry_points": [], "readme_bytes": 0, "fetched_files": [],
                    "metadata_dir": ""}
    base = "https://raw.githubusercontent.com/%s/%s/" % (slug, branch)
    for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "LICENCE"):
        text = get(base + name)
        if text and len(text) > 60:
            # shared honest classifier (2026-12-10): the old local LIC_PAT read
            # MPL-2.0 as GPL-3.0 and BSD-3 as BSD-2. One source of truth only.
            spdx = _classify(text)
            license_info = {"spdx": spdx or "unrecognised", "file": name}
            saved[name] = text
            break
    for name in META_MANIFESTS:
        text = get(base + name)
        if text:
            entry_points.append(name)
            saved[name] = text
    readme = readme_probe or get(base + "README.md")
    if readme:
        readme_bytes = len(readme)
        saved["README.md"] = readme
    meta_path = ""
    if saved and META_SAVE:
        try:
            os.makedirs(out_dir, exist_ok=True)
            for name, text in saved.items():
                with open(os.path.join(out_dir, name), "w",
                          encoding="utf-8", newline="\n") as fh:
                    fh.write(text)
            meta_path = out_dir
        except Exception:
            meta_path = ""
    return {"metadata_only": True, "license": license_info,
            "entry_points": entry_points, "readme_bytes": readme_bytes,
            "fetched_files": sorted(saved), "metadata_dir": meta_path}


def scan(root):
    files = 0
    size = 0
    langs = Counter()
    entry_points = []
    test_dirs = []
    for name in MANIFESTS:
        if os.path.exists(os.path.join(root, name)):
            entry_points.append(name)
    for name in TEST_DIRS:
        if os.path.isdir(os.path.join(root, name)):
            test_dirs.append(name)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in
                       (".git", "node_modules", "vendor", "dist", "build", "__pycache__")]
        for fn in filenames:
            files += 1
            try:
                size += os.path.getsize(os.path.join(dirpath, fn))
            except OSError:
                pass
            ext = os.path.splitext(fn)[1].lower()
            lang = EXT_LANG.get(ext)
            if lang:
                langs[lang] += 1
            if files > 3000:
                break
        if files > 3000:
            break
    head = ""
    try:
        p = subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, timeout=30)
        if p.returncode == 0:
            head = p.stdout.strip()
    except Exception:
        pass
    readme = 0
    for name in ("README.md", "readme.md", "README.rst", "README"):
        path = os.path.join(root, name)
        if os.path.isfile(path):
            readme = os.path.getsize(path)
            break
    return {"files": files, "size_mb": round(size / (1024 ** 2), 1),
            "languages": [k for k, _ in langs.most_common(5)],
            "entry_points": entry_points, "test_dirs": test_dirs,
            "readme_bytes": readme, "head_commit": head,
            "license": detect_license(root)}


JOURNAL = os.path.join(ROOT, "brain", "data", "repo_cards.journal.jsonl")


def _read_json_retry(path, tries=4):
    for i in range(tries):
        try:
            return json.load(open(path, encoding="utf-8"))
        except Exception:
            time.sleep(0.25 * (i + 1))
    return None


def _load_from_journal():
    """Last-resort recovery: replay the append-only journal."""
    data = {}
    try:
        with open(JOURNAL, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                    data[rec["slug"]] = rec["facts"]
                except Exception:
                    continue
    except Exception:
        return {}
    return data


def load_cards():
    data = _read_json_retry(CARDS)
    if isinstance(data, dict) and data:
        return data
    data = _read_json_retry(CARDS + ".bak")
    if isinstance(data, dict) and data:
        return data
    recovered = _load_from_journal()
    if recovered:
        save_cards(recovered)          # heal the file from the journal
    return recovered


def _append_journal(slug, facts):
    try:
        with open(JOURNAL, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"slug": slug, "facts": facts},
                                ensure_ascii=False) + "\n")
    except Exception:
        pass


def save_cards(data):
    """Atomic, single-writer save with a backup of the previous good file."""
    if os.path.exists(CARDS):
        # Write the backup through a tmp file: a disk-full copy must never
        # truncate the previous good .bak (seen 2026-12-18, .bak became 0 B).
        try:
            bak_tmp = CARDS + ".bak.tmp"
            with open(CARDS, "rb") as src, open(bak_tmp, "wb") as dst:
                dst.write(src.read())
            os.replace(bak_tmp, CARDS + ".bak")
        except Exception:
            try:
                os.remove(CARDS + ".bak.tmp")
            except OSError:
                pass
    tmp = "%s.%d.%d.tmp" % (CARDS, os.getpid(), threading.get_ident())
    for attempt in range(10):
        try:
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=0, sort_keys=True)
            break
        except OSError as exc:
            try:
                os.remove(tmp)
            except OSError:
                pass
            if attempt == 9:
                raise
            print("save_cards: %s; retry in 20s" % exc, flush=True)
            time.sleep(20)
    last = None
    for attempt in range(6):
        try:
            os.replace(tmp, CARDS)
            return
        except PermissionError as exc:   # OneDrive/AV can hold the file briefly
            last = exc
            time.sleep(0.3 * (attempt + 1))
    try:
        os.remove(tmp)
    except OSError:
        pass
    if last:
        raise last


_WRITE_LOCK = threading.Lock()


def merge_and_save(updates):
    """Re-read the file right before writing so nothing is ever dropped."""
    with _WRITE_LOCK:
        current = load_cards()
        current.update(updates)
        save_cards(current)
        for slug, facts in updates.items():
            _append_journal(slug, facts)
        return current


_PENDING_QUEUE = {}


def update_queue(slug, status, note):
    """Record the status in memory; flush_queue() writes them in one go."""
    _PENDING_QUEUE[slug.lower()] = (status, note)


def flush_queue():
    """Apply all pending status changes with ONE queue read + write."""
    if not _PENDING_QUEUE:
        return 0
    with _WRITE_LOCK:
        pending = dict(_PENDING_QUEUE)
        _PENDING_QUEUE.clear()
        try:
            queue = json.load(open(QUEUE, encoding="utf-8"))
        except Exception:
            return 0
        changed = 0
        for e in queue:
            key = str(e.get("key") or e.get("repo") or "").lower()
            hit = pending.get(key)
            if not hit:
                continue
            status, note = hit
            if e.get("status") == status and (e.get("evidence") or {}).get("note") == note:
                continue
            e["status"] = status
            e.setdefault("evidence", {})
            e["evidence"]["card"] = "brain/data/repo_cards.json"
            e["evidence"]["note"] = note
            e["native_registered_verified"] = True
            changed += 1
        if changed:
            tmp = QUEUE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(queue, fh, ensure_ascii=False, indent=1)
            os.replace(tmp, QUEUE)
        return changed


ATTEMPTS_FILE = os.path.join(ROOT, "brain", "data", "repo_attempts.json")


def _load_attempts():
    try:
        return json.load(open(ATTEMPTS_FILE, encoding="utf-8"))
    except Exception:
        return {}


def _save_attempts(data):
    tmp = ATTEMPTS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    os.replace(tmp, ATTEMPTS_FILE)


def bump_attempt(slug, note):
    """Count consecutive unverifiable passes; used to emit an honest 404 card."""
    with _WRITE_LOCK:
        data = _load_attempts()
        rec = data.get(slug) or {"count": 0}
        rec["count"] = int(rec.get("count", 0)) + 1
        rec["note"] = str(note)[:200]
        rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        data[slug] = rec
        _save_attempts(data)
        return rec["count"]


def clear_attempt(slug):
    with _WRITE_LOCK:
        data = _load_attempts()
        if slug in data:
            data.pop(slug, None)
            _save_attempts(data)


def log(line):
    with _WRITE_LOCK:
        new = not os.path.exists(LOG)
        try:
            with open(LOG, "a", encoding="utf-8") as fh:
                if new:
                    fh.write("# REPO CARD LOG — one line per integrated repo\n\n")
                fh.write(line + "\n")
        except OSError:
            pass


def integrate(slug, do_clone=True, metadata=True):
    slug = slug.strip().strip("/").lower()
    if "/" not in slug:
        return "SKIP (bad slug)"
    owner, _, repo = slug.partition("/")
    target = existing_clone(slug) or os.path.join(
        pick_root(), "%s__%s" % (owner, repo))
    cards = load_cards()
    had = os.path.isdir(target)
    note = ""
    deferred = had and not clone_ready(target)
    if deferred:
        # main() holds the single-writer lock, so a not-ready folder is a stale
        # half-clone from a crash/kill: remove it and clone fresh.
        try:
            _rmtree_force(target)
        except OSError:
            return "%s -> DEFERRED (cannot remove stale partial clone)" % slug
        if os.path.isdir(target):
            return "%s -> DEFERRED (stale partial clone still on disk)" % slug
        had = False
        note = "removed stale partial clone"
    if had:
        note = "already cloned"
    elif do_clone:
        root = pick_root()
        if not root:
            note = "disk blocked (no root with >= %.1f GB free)" % MIN_FREE_GB
        else:
            ok, info = clone(slug, target)
            note = ("cloned " + info) if ok else ("clone failed: " + info)
    else:
        note = "clone disabled"
    present = os.path.isdir(target) and clone_ready(target)
    facts = {"slug": slug, "url": "https://github.com/" + slug,
             "clone_path": target, "present": present,
             "verified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    if present:
        try:
            facts.update(scan(target))
        except Exception as exc:  # noqa: BLE001
            facts.update({"error": str(exc)[:120]})
        # a clone can vanish mid-run (failed clone cleanup) — re-check honestly
        if not os.path.isdir(target):
            present = False
            facts.update({"present": False, "files": 0, "size_mb": 0,
                          "languages": [], "entry_points": [], "test_dirs": [],
                          "license": {"spdx": "unknown", "file": ""},
                          "metadata_only": False})
        facts["metadata_only"] = False
        facts["present"] = present
    elif metadata:
        meta = fetch_metadata(slug)
        if not meta["license"]["file"] and not meta["entry_points"]:
            # nothing verifiable fetched (network down / repo moved)
            tries = bump_attempt(slug, note or "clone failed, metadata empty")
            if tries < 2:
                return ("%s -> DEFERRED (clone failed, metadata empty; try %d)"
                        % (slug, tries))
            # two independent passes could not verify it: record it honestly
            facts.update({"files": 0, "size_mb": 0, "languages": [],
                          "entry_points": [], "test_dirs": [], "readme_bytes": 0,
                          "head_commit": "", "metadata_only": False,
                          "unavailable": True,
                          "reason": "upstream not reachable (clone + metadata empty)",
                          "license": {"spdx": "unknown", "file": ""}})
            note += " | marked unavailable after %d attempts" % tries
        else:
            clear_attempt(slug)
            facts.update({"files": 0, "size_mb": 0, "languages": [],
                          "test_dirs": [], "head_commit": "",
                          "metadata_only": True})
            facts.update(meta)
    else:
        facts.update({"files": 0, "size_mb": 0, "languages": [],
                      "entry_points": [], "test_dirs": [], "readme_bytes": 0,
                      "head_commit": "", "metadata_only": False,
                      "license": {"spdx": "unknown", "file": ""}})
    cards[slug] = facts
    merge_and_save({slug: facts})
    licence = (facts.get("license") or {}).get("spdx") or "unknown"
    entry_points = facts.get("entry_points") or []
    if present:
        status = "CLONED_VERIFIED_CARD"
        clear_attempt(slug)
    elif facts.get("unavailable"):
        status = "UNAVAILABLE_UPSTREAM"
    elif facts.get("entry_points") or (facts.get("license") or {}).get("file"):
        status = "CARD_METADATA_VERIFIED_DISK_BLOCKED"
    else:
        status = "CARD_ONLY_DISK_BLOCKED"
    update_queue(slug, status, note)
    log("| %s | %s | %s | %s | %s | %s |" % (
        time.strftime("%Y-%m-%d %H:%M"), slug,
        "clone" if present else ("metadata" if facts.get("metadata_only") else "none"),
        licence, ",".join(entry_points[:4]) or "-",
        note))
    return "%s -> present=%s license=%s entry=%d %s" % (
        slug, present, licence, len(entry_points), note)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", action="append", default=[])
    ap.add_argument("--worklist", default="")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--no-clone", action="store_true")
    ap.add_argument("--no-metadata", action="store_true")
    args = ap.parse_args()

    # single-writer lock: do not run two card writers at once
    cards_path = globals().get("CARDS") or os.path.join(
        ROOT, "brain", "data", "repo_cards.json")
    lock = os.path.join(os.path.dirname(cards_path), "repo_cards.lock")
    if os.path.exists(lock):
        try:
            age = time.time() - os.path.getmtime(lock)
        except OSError:
            age = 0
        if age < 6 * 3600:
            print("another integrate run holds the lock (%.0f min old); exiting" % (age / 60))
            return 0
    with open(lock, "w", encoding="utf-8") as fh:
        fh.write(str(os.getpid()))
    try:
        return _run(args)
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


def _run(args):
    targets = list(args.slug)
    if args.worklist:
        for line in open(args.worklist, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                targets.append(line)
    seen, ordered = set(), []
    for t in targets:
        k = t.lower()
        if k not in seen:
            seen.add(k)
            ordered.append(t)
    ordered = ordered[: max(1, args.limit)]
    print("targets: %d (free D: %.2f GB)" % (len(ordered), free_gb()), flush=True)
    done = 0
    already = load_cards()
    for i, slug in enumerate(ordered, 1):
        key = slug.lower()
        if key in already and already[key].get("present"):
            continue
        result = integrate(slug, not args.no_clone, not args.no_metadata)
        done += 1
        if i % 10 == 0 or i == len(ordered):
            print("[%d/%d] %s (free %.2f GB)" % (i, len(ordered), result, free_gb()),
                  flush=True)
    flush_queue()
    print("done %d/%d, free D: %.2f GB" % (done, len(ordered), free_gb()))


if __name__ == "__main__":
    main()
