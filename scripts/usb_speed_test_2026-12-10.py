# -*- coding: utf-8 -*-
"""Measure real read/write speed on a target drive (temp file, removed after)."""
import os
import sys
import time


def main(drive):
    path = os.path.join(drive, "_speedtest_oktimas.bin")
    block = b"\0" * (4 * 1048576)
    mb = 96
    t0 = time.time()
    with open(path, "wb") as fh:
        for _ in range(mb // 4):
            fh.write(block)
        fh.flush()
        os.fsync(fh.fileno())
    w = time.time() - t0
    t1 = time.time()
    n = 0
    with open(path, "rb") as fh:
        while True:
            b = fh.read(4 * 1048576)
            if not b:
                break
            n += len(b)
    r = time.time() - t1
    os.remove(path)
    print("%s write %.1f MB/s  read %.1f MB/s  (%d MB)" % (drive, mb / w, (n / 1048576.0) / r, mb),
          flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "F:\\"))
