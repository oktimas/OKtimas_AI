import os, time
open("D:/_move_logs/auto_move.lock","w").write(str(os.getpid()))
time.sleep(3600)
