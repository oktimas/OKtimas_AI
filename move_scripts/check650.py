import json, os

ST = "C:/Users/Ibm/OneDrive/Desktop/OKtimas_AI/repo_sync/state"

def sample(name, n=3):
    d = json.loads(open(os.path.join(ST, name), encoding="utf-8").read())
    repos = d.get("repos", d) if isinstance(d, dict) else d
    print("==", name, "n=", len(repos))
    for k, v in list(repos.items())[:n]:
        print("  ", k, "->", {kk: vv for kk, vv in v.items() if kk in ("status", "target", "archive", "bytes", "kind", "sha256", "visible_size")})
    tg = {}
    for k, v in repos.items():
        t = v.get("target")
        tg[t] = tg.get(t, 0) + 1
    print("  targets:", tg)
    return repos

r1 = sample("archive_650d_t.json")
r2 = sample("archive_650d_t_missing.json")
r3 = sample("archive_650d.json")

D = "D:/OKTIMAS_REPOS_650D_SRC"
ds = set(os.listdir(D))
print("D 650D_SRC dirs:", len(ds))
t_arc = {v.get("archive"): k for k, v in r1.items() if v.get("status") == "uploaded"}
covered = [d for d in ds if (d.replace("__", "__") + ".tar.gz") in t_arc]
print("D dirs covered by archive_650d_t uploaded:", len(covered), "of", len(ds))
un = sorted(ds - set(covered))[:10]
print("uncovered sample:", un[:10])
