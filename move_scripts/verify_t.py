"""Final verification of the OKTIMAS C:/D: -> T: move."""
import json
import os
import time

T = "T:/OKTIMAS_FROM_CD"
ROOTS = ["OKTIMAS_REPOS_905", "OKTIMAS_REPOS_650M_FROMC", "OKTIMAS_REPOS_650GK",
         "OKTIMAS_REPOS_650J", "OKTIMAS_REPOS_650GK_SRC", "OKTIMAS_REPOS_210_SRC",
         "OKTIMAS_REPOS_650D_SRC", "OKTIMAS_REPOS_650E", "OKTIMAS_REPOS_168",
         "OKTIMAS_REPOS_650B", "OKTIMAS_REPOS_1000", "OKTIMAS_REPOS"]
LOGS = "D:/_move_logs"


def state(name):
    p = "%s/tar_state_%s.json" % (LOGS, name)
    try:
        return json.loads(open(p, encoding="utf-8").read())
    except Exception:  # noqa: BLE001
        return None


print("time", time.strftime("%Y-%m-%d %H:%M:%S"))
for d in "CDT":
    try:
        import shutil
        print("free %s: %.2f GB" % (d, shutil.disk_usage(d + ":/").free / 1e9))
    except OSError:
        pass

print("\n[1] C: live workspace + snapshot")
live = "C:/Users/Ibm/OneDrive/Desktop/OKtimas_AI"
print("  live dir exists:", os.path.isdir(live))
snap = T + "/C/OKtimas_AI_FULL_20261224.tar.gz"
try:
    sz = os.path.getsize(snap)
    with open(snap, "rb") as f:
        mg = f.read(2)
    print("  snapshot:", sz, "bytes, gzip magic ok:", mg == b"\x1f\x8b")
except OSError as e:
    print("  snapshot ERR", e)

print("\n[2] backups")
try:
    z = [n for n in os.listdir(T + "/OKTIMAS_BACKUPS")]
    print("  T:/OKTIMAS_BACKUPS entries:", len(z))
except OSError as e:
    print("  ERR", e)

print("\n[3] repo roots on T: vs state")
allok = True
for r in ROOTS:
    d = T + "/D/" + r
    st = state(r)
    files = []
    try:
        files = [n for n in sorted(os.listdir(d)) if n.endswith(".tar")]
        tot = sum(os.path.getsize(d + "/" + n) for n in files)
        bad = [n for n in files if open(d + "/" + n, "rb").read(6) not in (b"BATCH_", b"OKTIMA")]
        stat = "state done=%d batches=%d" % (len(st["done_repos"]), len(st["batches"])) if st else "NO STATE"
        src_gone = not os.path.isdir("D:/" + r)
        flag = "OK" if (files and not bad and st and len(st["batches"]) >= len(files) and src_gone) else "CHECK"
        if flag != "OK":
            allok = False
        print("  %-26s %s files=%d tot=%.2fGB badmagic=%d src_gone=%s %s"
              % (r, flag, len(files), tot / 1e9, len(bad), src_gone, stat))
    except OSError as e:
        print("  %-26s ERR %s" % (r, e))
        allok = False
print("\nALL ROOTS OK:", allok)
print("auto_state:", open(LOGS + "/auto_state.json", encoding="utf-8").read().replace("\n", " "))
done_flag = LOGS + "/auto_DONE.flag"
print("DONE flag:", os.path.exists(done_flag))
