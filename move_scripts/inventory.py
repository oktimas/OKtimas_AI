import os, time, sys

LOG = "D:/_move_logs/inventory.log"
L = open(LOG, "w", buffering=1)
L.write("INV %s\n" % time.strftime("%Y-%m-%d %H:%M:%S"))

def walk_stats(p):
    tot = 0; cnt = 0; big = []
    for r, ds, fs in os.walk(p):
        for f in fs:
            try:
                s = os.path.getsize(os.path.join(r, f))
                tot += s; cnt += 1
            except Exception:
                pass
    return tot, cnt

roots = []
for d in sorted(os.listdir("D:/")):
    if d.upper().startswith(("OKTIMAS", "AGENT")):
        roots.append("D:/" + d)
for d in ["oktimas_ci_temp", "oktimas_scratch", "oktimas_workspace", "okt_archive_tmp"]:
    if os.path.isdir("D:/" + d):
        roots.append("D:/" + d)
for d in sorted(os.listdir("E:/")):
    if d != "System Volume Information":
        roots.append("E:/" + d)
roots.append("C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_BACKUPS")
roots.append("C:/Users/Ibm/OneDrive/Desktop/OKTIMAS_AI")

for p in roots:
    t0 = time.time()
    try:
        tot, cnt = walk_stats(p)
        L.write("%s | %.2f GB | %d files | %.1fs\n" % (p, tot / 1e9, cnt, time.time() - t0))
    except Exception as e:
        L.write("%s | ERR %s\n" % (p, e))
L.write("DONE %s\n" % time.strftime("%H:%M:%S"))
L.close()
