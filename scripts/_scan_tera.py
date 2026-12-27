import os, re, json
from pathlib import Path

LIST = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain\data\empire_user_list_500_2026-12-18.txt")
rows = {}
for line in LIST.read_text(encoding="utf-8-sig").splitlines():
    if "|" in line and not line.startswith("#"):
        a, b = line.split("|", 1)
        if a.strip().isdigit():
            rows[int(a.strip())] = b.strip()
want = {s.replace("/", "__").lower(): s for s in rows.values()}
want_tar = {s.replace("/", "__").lower(): s for s in rows.values()}


def norm(x):
    return re.sub(r"[^a-z0-9]+", "_", x.lower()).strip("_")


wnorm = {norm(k): v for k, v in want.items()}

for sub in ["OKTIMAS_SNAPSHOTS", "OKTIMAS_TARBALLS", "OKTIMAS_REPOS", "OKTIMAS_REPOS_SEC1000", "OKTIMAS_FROM_CD"]:
    p = "T:/" + sub
    try:
        names = os.listdir(p)
    except Exception as e:
        print(sub, "ERR", e)
        continue
    print("---", sub, "count", len(names))
    hits = []
    for n in names:
        base = n
        for suf in (".tar.gz", ".tar", ".tgz", ".zip"):
            if base.endswith(suf):
                base = base[: -len(suf)]
        k = norm(base)
        if k in wnorm:
            hits.append((n, wnorm[k]))
    print("  hits for our 500:", len(hits), hits[:5])
    print("  sample:", names[:6])
