import os, re, json, time
from pathlib import Path

ROOT = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI")
LIST = ROOT / "brain/data/empire_user_list_500_2026-12-18.txt"
OUT = ROOT / "repo_sync/state/hassan500_live_scan_2026-12-20.json"


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


rows = {}
for line in LIST.read_text(encoding="utf-8-sig").splitlines():
    if "|" in line and not line.startswith("#"):
        a, b = line.split("|", 1)
        if a.strip().isdigit():
            rows[int(a.strip())] = b.strip()

want = {norm(slug.replace("/", "")): slug for slug in rows.values()}
want_name = {}
for slug in rows.values():
    owner, name = slug.split("/", 1)
    want_name.setdefault(norm(name), []).append(slug)

hits = {}
t0 = time.time()
drive_roots = []
for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
    base = Path(letter + ":\\")
    if not base.exists():
        continue
    try:
        for e in os.scandir(base):
            if e.is_dir() and ("OKTIMAS" in e.name.upper() or "REPO" in e.name.upper() or "AGENT" in e.name.upper()):
                drive_roots.append(Path(e.path))
    except OSError as exc:
        print("scan error", base, exc)
# also project subdirs
for sub in ["integrations", "external_clones", "_vendor", "github_research/repos", "anthropics_skills_clone"]:
    p = ROOT / sub
    if p.is_dir():
        drive_roots.append(p)

print("roots to scan:", len(drive_roots), flush=True)
for r in drive_roots:
    try:
        entries = list(os.scandir(r))
    except OSError as exc:
        print("  cannot list", r, exc)
        continue
    # only go 1 level deep: entries that are dirs
    for e in entries:
        if not e.is_dir(follow_symlinks=False):
            continue
        name = e.name
        if "__" in name:
            owner, repo = name.split("__", 1)
            repo = re.sub(r"(_meta|_lp)$", "", repo)
            key = norm(owner + repo)
            if key in want and want[key] not in hits:
                hits[want[key]] = e.path
            else:
                k2 = norm(repo)
                if k2 in want_name and len(want_name[k2]) == 1 and want_name[k2][0] not in hits:
                    hits[want_name[k2][0]] = e.path
        else:
            key = norm(name)
            if key in want and want[key] not in hits:
                hits[want[key]] = e.path

matched_nums = {n for n, s in rows.items() if s in hits}
print(f"elapsed={time.time()-t0:.1f}s roots={len(drive_roots)} matched={len(hits)}/500")
print("missing:", [n for n in rows if n not in matched_nums][:40], "...")
# per root counts
from collections import Counter
print(Counter(Path(p).parent.as_posix() for p in hits.values()).most_common(15))
OUT.write_text(json.dumps({"matched": hits, "roots": [str(r) for r in drive_roots]}, indent=1, ensure_ascii=False), encoding="utf-8")
print("written", OUT)
