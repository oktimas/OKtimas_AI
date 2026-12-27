import sys, time
sys.path.insert(0, r"D:\_move_logs")
import tmove
rel = "OKTIMAS_FROM_CD/D/OKTIMAS_REPOS_1000/batch_20261227_1732_009.tar"
ok = tmove.wait_uploaded(rel, timeout=1500, step=10)
print("UPLOAD CONFIRMED:", ok)
if ok:
    tp = "T:/OKTIMAS_FROM_CD/D/OKTIMAS_REPOS_1000/batch_20261227_1732_009.tar"
    print("T size:", tmove.wait_size(tp, 0) or True)
    import os
    print("T size bytes:", os.path.getsize(tp))
