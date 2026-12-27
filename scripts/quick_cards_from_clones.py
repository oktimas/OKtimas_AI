# -*- coding: utf-8 -*-
"""Fast card builder for clones on slow/extra drives (bounded work per repo).

Kyun
    `rebuild_cards_from_clones.py` poora tree walk karta hai — slow drives
    (G..Y/USB) par ye ghanton leta hai. Yahan har repo par **bounded** kaam:
    top-level listing + manifest presence + LICENSE detect + HEAD commit.

Honesty
    * `files` sirf 500 tak ginte hain -> `files_capped: true`
    * jo field nahi mila wo khaali rehta hai (guess nahi)
    * `scan_mode: "bounded"` card me likha jata hai

Usage
  python scripts/quick_cards_from_clones.py --check
  python scripts/quick_cards_from_clones.py
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from brain.license_detect import classify_file  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
JOURNAL = os.path.join(ROOT, "brain", "data", "repo_cards.quick.jsonl")
ROOTS = [r"%s:\OKTIMAS_REPOS" % d for d in "GDTUVWXYF"]
MANIFESTS = ["pyproject.toml", "setup.py", "setup.cfg", "package.json", "go.mod",
             "Cargo.toml", "pom.xml", "build.gradle", "composer.json", "Gemfile",
             "Dockerfile", "docker-compose.yml", "Makefile", "CMakeLists.txt"]
LIC_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md",
             "LICENCE", "LICENSE.rst", "LICENSE-MIT", "LICENSE-APACHE")
MAX_FILES = 500
MAX_DEPTH = 3


def load_jsonl(path):
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            if rec.get("slug"):
                out[rec["slug"].lower()] = rec
    return out


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else default
    except Exception:  # noqa: BLE001
        return default


def git_head(root):
    try:
        out = subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=20)
        return (out.stdout or "").strip()[:12] if out.returncode == 0 else ""
    except Exception:  # noqa: BLE001
        return ""


def bounded_scan(root):
    """Bounded facts: files (cap), size (cap), languages, manifests, license."""
    files = 0
    size = 0
    langs = {}
    capped = False
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath[len(root):].count(os.sep)
        if depth >= MAX_DEPTH:
            dirnames[:] = []
        dirnames[:] = [d for d in dirnames
                       if d not in {".git", "node_modules", "vendor", "dist",
                                    "build", "__pycache__", ".venv", "venv",
                                    "target", "coverage"}]
        for name in filenames:
            files += 1
            if files > MAX_FILES:
                capped = True
                break
            try:
                size += os.path.getsize(os.path.join(dirpath, name))
            except OSError:
                pass
            ext = os.path.splitext(name)[1].lower()
            if ext in {".py", ".js", ".ts", ".tsx", ".go", ".rs", ".java", ".rb",
                       ".php", ".c", ".cpp", ".cs", ".kt", ".swift", ".html"}:
                langs[ext] = langs.get(ext, 0) + 1
        if capped:
            break
    entry = [m for m in MANIFESTS if os.path.exists(os.path.join(root, m))]
    licence = {"spdx": "", "file": ""}
    for name in LIC_NAMES:
        path = os.path.join(root, name)
        if os.path.isfile(path):
            spdx = classify_file(path)
            licence = {"spdx": spdx or "unrecognised", "file": name}
            break
    langs = dict(sorted(langs.items(), key=lambda kv: -kv[1])[:5])
    return {"files": files, "files_capped": capped,
            "size_mb": round(size / (1024 * 1024.0), 1), "size_capped": capped,
            "language_ext": langs, "entry_points": entry, "license": licence,
            "head_commit": git_head(root), "scan_mode": "bounded"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    cards = load(CARDS, {})
    quick = load_jsonl(JOURNAL)
    todo = []
    for root in ROOTS:
        if not os.path.isdir(root):
            continue
        for name in os.listdir(root):
            if "__" not in name:
                continue
            path = os.path.join(root, name)
            if not os.path.isdir(path):
                continue
            slug = name.replace("__", "/", 1).lower()
            if slug in quick:
                continue
            todo.append((slug, path))
    print("dirs on roots: %d | new to scan: %d" % (len(todo) + len(quick), len(todo)),
          flush=True)
    if args.check:
        for slug, path in todo[:20]:
            print("  %-45s %s" % (slug, path))
        return 0

    with open(JOURNAL, "a", encoding="utf-8") as jh:
        for i, (slug, path) in enumerate(todo, 1):
            facts = {"slug": slug, "url": "https://github.com/" + slug,
                     "clone_path": path, "present": True,
                     "metadata_only": False,
                     "verified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                     "source": "quick_cards_from_clones"}
            try:
                facts.update(bounded_scan(path))
            except Exception as exc:  # noqa: BLE001
                facts["scan_error"] = str(exc)[:160]
            quick[slug] = facts
            jh.write(json.dumps(facts, ensure_ascii=False) + "\n")
            jh.flush()
            if i % 25 == 0 or i == len(todo):
                print("  scanned %d/%d" % (i, len(todo)), flush=True)

    merged = dict(cards)
    merged.update(quick)
    if not merged:
        print("REFUSED: empty")
        return 1
    tmp = CARDS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(merged, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, CARDS)
    present = sum(1 for v in merged.values() if v.get("present"))
    print("cards: %d (%d present) -> %s" % (len(merged), present, CARDS))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
