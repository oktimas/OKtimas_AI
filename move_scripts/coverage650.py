import json, os

ST = "C:/Users/Ibm/OneDrive/Desktop/OKtimas_AI/repo_sync/state"
d1 = json.loads(open(os.path.join(ST, "archive_650d_t.json"), encoding="utf-8").read())["repos"]
d2 = json.loads(open(os.path.join(ST, "archive_650d_t_missing.json"), encoding="utf-8").read())["repos"]
slugs = set(d1) | {k for k, v in d2.items() if v.get("status") == "uploaded"}

D = "D:/OKTIMAS_REPOS_650D_SRC"
ds = sorted(os.listdir(D))
cov = [x for x in ds if x.replace("__", "/") in slugs]
unc = [x for x in ds if x.replace("__", "/") not in slugs]
print("650D_SRC dirs=%d covered=%d uncovered=%d" % (len(ds), len(cov), len(unc)))
print("uncovered:", unc[:20])

# which tarballs exist on T
try:
    tl = set(os.listdir("T:/OKTIMAS_TARBALLS/650d"))
except Exception as e:
    tl = set(); print("T list err", e)
arc = sorted({v["archive"] for v in d1.values() if v.get("status") == "uploaded"})
print("batch archives in state:", len(arc), arc[:10])
print("batch archives present on T:", sum(1 for a in arc if a in tl), "of", len(arc))
miss_arc = [v["archive"] for v in d2.values() if v.get("status") == "uploaded"]
print("codeload tarballs present on T:", sum(1 for a in miss_arc if a in tl), "of", len(miss_arc))
