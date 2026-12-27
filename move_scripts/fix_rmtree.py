import re
p = "D:/_move_logs/tar_batch.py"
src = open(p, encoding="utf-8").read()
lines = src.splitlines()
s = next(i for i, l in enumerate(lines) if l.startswith("def rmtree_force"))
e = next(i for i, l in enumerate(lines) if l.startswith("def load_state"))
new = '''def rmtree_force(p):
    """Delete a tree, long-path safe. Returns True when gone."""
    bs = chr(92)
    pref = bs + bs + "?" + bs
    sp = str(p)
    if not sp.startswith(pref):
        p = pref + os.path.abspath(sp).replace("/", bs)

    def onexc(func, path, exc):
        try:
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
            func(path)
        except OSError:
            pass

    for _ in range(3):
        try:
            shutil.rmtree(p, onexc=onexc)
        except TypeError:
            try:
                shutil.rmtree(p, onerror=lambda f, pa, ex: onexc(f, pa, ex))
            except OSError:
                pass
        except OSError:
            pass
        if not os.path.exists(p):
            return True
    return not os.path.exists(p)


'''.splitlines()
out = lines[:s] + new + lines[e:]
open(p, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("patched rmtree_force, lines", s, e)
