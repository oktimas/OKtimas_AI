import json, os, subprocess, re

r = json.load(open(r"D:\oktimas_scratch\dead_audit.json"))
tracked = set(subprocess.check_output(["git", "ls-files"], text=True).split())
tracked = {t.replace("\\", "/") for t in tracked}


def mod2path(m):
    parts = m.split(".")
    return os.path.join(*parts[:-1], parts[-1] + ".py")


cands = []
for m in r["quarantine_modules"]:
    p = mod2path(m)
    if os.path.isfile(p):
        cands.append({"mod": m, "path": p.replace("\\", "/")})

# regex on module basename WITHOUT .py, word-boundary safe
names = sorted({os.path.basename(c["path"])[:-3] for c in cands})  # strip .py
alt = "|".join(re.escape(n) for n in names)
many = len(alt)
print("candidate names:", len(names), "regex len:", many)
# git grep -l -E '<alt>' -- .  ; single pass over tracked tree
filespec = subprocess.run(
    ["git", "grep", "-l", "-E", alt, "--", "."],
    capture_output=True, text=True,
)
print("git grep exit:", filespec.returncode)
hits = set()
for line in (filespec.stdout or "").splitlines():
    line = line.strip()
    if line:
        hits.add(line.replace("\\", "/"))
# ALSO scan untracked/modified working tree bytes (other session files)
stat = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout
dirty = set()
for line in stat.splitlines():
    if line:
        p = line[3:].strip()
        if p:
            dirty.add(p.replace("\\", "/"))
print("total tracked files matching any name:", len(hits))
print("untracked+modified files in worktree:", len(dirty))

name2mod = {os.path.basename(c["path"])[:-3]: c["mod"] for c in cands}
hits_by_name = {}
for h in hits:
    base = os.path.basename(h)
    stem = base[:-3] if base.endswith(".py") else base
    if stem in name2mod:
        hits_by_name.setdefault(name2mod[stem], []).append(h)

# A candidate is UNSAFE if its module-name appears in any OTHER file (not itself)
def grep_module_stem(stem):
    out = subprocess.run(["git", "grep", "-n", "-E", re.escape(stem) + r"\b", "--", ":!*" + stem + ".py"],
                         capture_output=True, text=True)
    # note: :! excludes exact path; matching stem in docs or strings counts
    lines = [l for l in (out.stdout or "").splitlines()]
    return lines[:4]

safe, referenced, recent = [], [], []
import time
now = time.time()
for c in cands:
    stem = os.path.basename(c["path"])[:-3]
    # exclude self-file reference
    refs = [l for l in grep_module_stem(stem) if not l.startswith(c["path"] + ":")]
    age_h = (now - os.path.getmtime(c["path"])) / 3600
    if refs:
        referenced.append((c["mod"], refs[:2]))
    elif age_h <= 48:
        recent.append(c["mod"])
    else:
        safe.append(c["mod"])

print()
print("=== FINAL ===")
print("referenced elsewhere (NOT safe):", len(referenced))
print("tracked+unref but recent<=48h:", len(recent))
print("SAFE (tracked+unref+>48h):", len(safe))
print("--- referenced sample (12) ---")
for m, rr in referenced[:12]:
    print(f"  {m} <- {rr[0][:110]}")
print("--- recent sample (12) ---")
for m in recent[:12]:
    print("  ", m)
json.dump({"safe": safe, "referenced": [(m, rr[:2]) for m, rr in referenced], "recent": recent},
          open(r"D:\oktimas_scratch\dead_classified.json", "w"), indent=1)
print("saved.")
