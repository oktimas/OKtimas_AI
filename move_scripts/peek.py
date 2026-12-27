import os, time, sys

def peek(p, n=8):
    t0 = time.time()
    try:
        e = os.listdir(p)
    except Exception as ex:
        print("ERR", p, ex); return
    print("%s : %d entries (%.1fs)" % (p, len(e), time.time() - t0))
    for x in sorted(e)[:n]:
        fp = os.path.join(p, x)
        try:
            if os.path.isdir(fp):
                try:
                    c = len(os.listdir(fp))
                except Exception:
                    c = -1
                print("   D %s (%d)" % (x, c))
            else:
                print("   F %s %d" % (x, os.path.getsize(fp)))
        except Exception as ex:
            print("   ? %s %s" % (x, ex))

for p in ["D:/OKTIMAS_REPOS", "D:/OKTIMAS_REPOS_1000", "D:/OKTIMAS_REPOS_650B",
          "D:/OKTIMAS_REPOS_650D_SRC", "D:/OKTIMAS_REPOS_168"]:
    peek(p, 5)

for p in ["T:/OKTIMAS_REPOS", "T:/OKTIMAS_REPOS_1000", "T:/OKTIMAS_REPOS_650B",
          "T:/OKTIMAS_REPOS_650D_SRC", "T:/OKTIMAS_TARBALLS", "T:/OKTIMAS_TARBALLS/650d",
          "T:/AGENT_ARCHIVES", "T:/OKTIMAS_GALAXY"]:
    peek(p, 5)
