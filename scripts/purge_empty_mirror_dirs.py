"""Delete mirror directories that contain no working-tree files.

A directory with 0 non-.git files cannot be read by the agent: it is either a
killed clone (objects, no HEAD) or a clone with an empty checkout. Either way it
holds disk space and delivers nothing. This removes ONLY those directories and
reports what it freed; anything with at least one code file is left alone.
"""
import os
import shutil
import sys

ROOT = r"D:\OKTIMAS_REPOS"
APPLY = "--delete" in sys.argv


def work_files(path, cap=1):
    n = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d != ".git"]
        n += len(files)
        if n >= cap:
            return n
    return n


def size(path):
    t = 0
    for root, _d, files in os.walk(path):
        for f in files:
            try:
                t += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return t


names = sorted(d for d in os.listdir(ROOT)
               if os.path.isdir(os.path.join(ROOT, d)) and not d.startswith(("_", "$")))

empty, kept = [], 0
for name in names:
    p = os.path.join(ROOT, name)
    if work_files(p) == 0:
        empty.append((name, p, size(p)))
    else:
        kept += 1

total = sum(e[2] for e in empty)
print(f"dirs total   : {len(names)}")
print(f"with code    : {kept}")
print(f"empty (no code): {len(empty)}  = {total / (1024 ** 3):.2f} GB")

if not APPLY:
    print("\nreport only — pass --delete to remove the empty ones")
    for n, _p, s in sorted(empty, key=lambda x: -x[2])[:15]:
        print(f"   {n:<46} {s / (1024 ** 2):8.1f} MB")
    raise SystemExit(0)

removed, freed = 0, 0
for n, p, s in empty:
    for root, dirs, files in os.walk(p):
        for x in dirs + files:
            try:
                os.chmod(os.path.join(root, x), 0o700)
            except OSError:
                pass
    try:
        shutil.rmtree(p)
        removed += 1
        freed += s
    except OSError as exc:
        print(f"   could not remove {n}: {exc}")

print(f"\nremoved {removed} empty directories, freed {freed / (1024 ** 3):.2f} GB")
