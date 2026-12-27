import sys
sys.path.insert(0, r"D:\_move_logs")
import tmove
ok = tmove.restart_mount("D:/_move_logs/restart_mount.log", wait=40)
print("MOUNT OK:", ok)
print("T free:", tmove.t_free())
