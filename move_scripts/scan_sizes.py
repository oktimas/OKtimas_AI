import os, time
OUT = "D:/_move_logs/repos_sizes.txt"
tot = 0
cnt = 0
with open(OUT, "w", encoding="utf-8") as fo:
    for d in sorted(os.listdir("D:/")):
        if not d.startswith("OKTIMAS_REPOS"):
            continue
        b = 0
        n = 0
        big = 0
        for r, ds, fs in os.walk("D:/" + d):
            for f in fs:
                try:
                    s = os.path.getsize(os.path.join(r, f))
                    b += s
                    n += 1
                except OSError:
                    pass
        sub = 0
        try:
            for x in os.listdir("D:/" + d):
                if os.path.isdir("D:/" + d + "/" + x):
                    sub += 1
        except OSError:
            pass
        fo.write("%-30s %8.2fGB %7d files %4d subdirs\n" % (d, b / 1e9, n, sub))
        fo.flush()
        tot += b
        cnt += 1
    fo.write("TOTAL %.2fGB in %d dirs  (%s)\n" % (tot / 1e9, cnt, time.strftime("%H:%M:%S")))
