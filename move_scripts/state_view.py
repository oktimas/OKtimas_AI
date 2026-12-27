import json, os, sys, time

ROOT = "C:/Users/Ibm/OneDrive/Desktop/OKTIMas_AI"
ST = os.path.join(ROOT, "repo_sync", "state")

def brief(name):
    p = os.path.join(ST, name)
    if not os.path.exists(p):
        print("STATE", name, "MISSING"); return
    try:
        d = json.loads(open(p, encoding="utf-8").read())
    except Exception as e:
        print("STATE", name, "ERR", e); return
    if not isinstance(d, dict):
        print("STATE", name, "list len", len(d)); return
    repos = d.get("repos", d)
    if not isinstance(repos, dict):
        print("STATE", name, "type", type(repos).__name__, "keys", list(d.keys())[:8]); return
    cnt = {}
    bytes_ = 0
    for k, v in repos.items():
        if not isinstance(v, dict):
            continue
        st = v.get("status") or v.get("phase") or "?"
        cnt[st] = cnt.get(st, 0) + 1
        bytes_ += int(v.get("bytes") or 0)
    print("STATE", name, "n=%d" % len(repos), "bytes=%.2fGB" % (bytes_ / 1e9), cnt)

try:
    files = sorted(os.listdir(ST))
except Exception as e:
    files = []
    print("STATE dir err", e)
print("STATE files:", len(files))
for f in files:
    if f.endswith(".json"):
        brief(f)

for d in ["T:/", "T:/OKTIMAS_REPOS", "T:/OKTIMAS_TARBALLS/650d", "T:/OKTIMAS_TARBALLS", "T:/OKTIMAS_GALAXY", "T:/AGENT_ARCHIVES"]:
    t0 = time.time()
    try:
        n = len(os.listdir(d))
        print("T %s entries=%d (%.1fs)" % (d, n, time.time() - t0))
    except Exception as e:
        print("T %s ERR %s" % (d, e))
