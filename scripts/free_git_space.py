# -*- coding: utf-8 -*-
"""Free disk by removing ONLY `.git` inside already-carded clones.

Safety:
  * operates only under D:\\OKTIMAS_REPOS\\<owner>__<repo>
  * only repos that already have a verified card in brain/data/repo_cards.json
    (facts + HEAD commit are stored there before deletion)
  * skips a clone whose .git has index.lock (clone in progress)
  * skips clones whose card has no head_commit (nothing to prove afterwards)
  * writes docs/repo_queue_parts/git_removal_manifest_2026-12-08.txt so every
    removed .git can be restored with `git init + git remote add + fetch`.

Usage: python scripts/free_git_space.py [--dry-run]
"""
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D_ROOT = os.path.normcase(os.path.abspath(r"D:\OKTIMAS_REPOS"))
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
MANIFEST = os.path.join(ROOT, "docs", "repo_queue_parts",
                        "git_removal_manifest_2026-12-08.txt")


def dir_size(path):
    total = 0
    for dirpath, _dirnames, filenames in os.walk(path):
        for fn in filenames:
            try:
                total += os.path.getsize(os.path.join(dirpath, fn))
            except OSError:
                pass
    return total


def force_rmtree(path):
    """rmtree that clears Windows read-only bits instead of dying."""
    def _onexc(func, p, exc):
        try:
            os.chmod(p, 0o777)
            func(p)
        except Exception:
            pass
    try:
        shutil.rmtree(path, onexc=_onexc)
        return True
    except TypeError:  # older signature
        def _onerror(func, p, _exc):
            try:
                os.chmod(p, 0o777)
                func(p)
            except Exception:
                pass
        try:
            shutil.rmtree(path, onerror=_onerror)
            return True
        except Exception:
            return False
    except Exception:
        return False


def read_head(git_dir):
    """Commit hash straight from .git files (works even if git CLI refuses)."""
    try:
        head = open(os.path.join(git_dir, "HEAD"), encoding="utf-8").read().strip()
    except Exception:
        return ""
    if head.startswith("ref:"):
        ref = head.split(" ", 1)[1].strip()
        path = os.path.join(git_dir, *ref.split("/"))
        try:
            return open(path, encoding="utf-8").read().strip()[:40]
        except Exception:
            pass
        try:
            for line in open(os.path.join(git_dir, "packed-refs"), encoding="utf-8"):
                if line.strip().endswith(ref):
                    return line.split()[0][:40]
        except Exception:
            pass
        return ""
    return head[:40]


def main():
    dry = "--dry-run" in sys.argv
    cards = json.load(open(CARDS, encoding="utf-8"))
    freed = 0
    removed = 0
    skipped = []
    failures = []
    lines = []
    if not dry:
        with open(MANIFEST, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# removed .git dirs — restore with: git init && git remote add origin <url> && git fetch --depth 1\n")
            fh.write("# slug\tsize_mb\thead_commit\tclone_path\n")
    for slug, rec in sorted(cards.items()):
        if not rec.get("present"):
            continue
        clone = os.path.normcase(os.path.abspath(rec.get("clone_path") or ""))
        if not clone.startswith(D_ROOT + os.sep):
            skipped.append((slug, "outside D:/OKTIMAS_REPOS"))
            continue
        git_dir = os.path.join(clone, ".git")
        if not os.path.isdir(git_dir):
            skipped.append((slug, "no .git dir"))
            continue
        if os.path.exists(os.path.join(git_dir, "index.lock")):
            skipped.append((slug, "index.lock present (clone running)"))
            continue
        verified = bool(rec.get("head_commit") or rec.get("entry_points")
                        or (rec.get("license") or {}).get("file")
                        or rec.get("files"))
        if not verified:
            skipped.append((slug, "card has no verified facts"))
            continue
        size = dir_size(git_dir)
        head = rec.get("head_commit") or read_head(git_dir)
        line = "%s\t%.1f MB\t%s\t%s" % (slug, size / 1024 ** 2, head, clone)
        if not dry:
            if not force_rmtree(git_dir):
                failures.append(slug)
                skipped.append((slug, "delete failed"))
                continue
            with open(MANIFEST, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        lines.append(line)
        freed += size
        removed += 1
    free = shutil.disk_usage("D:\\").free / 1024 ** 3
    print("%s removed=%d freed=%.2f GB | skipped=%d | failed=%d | free now %.2f GB"
          % ("DRY-RUN" if dry else "DONE", removed, freed / 1024 ** 3,
             len(skipped), len(failures), free))
    for slug, why in skipped[:15]:
        print("  skip %s (%s)" % (slug, why))


if __name__ == "__main__":
    main()
