"""Who drags matplotlib / opentelemetry / pandas into the boot path?

`-X importtime` prints modules in completion order, so the importer of a package is
one of the entries printed just before it that has a larger cumulative time.

Usage: python scripts/importtime_owner.py [package ...]
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def rows(text: str) -> list[tuple[int, int, str]]:
    out = []
    for line in text.splitlines():
        if "import time" not in line or "|" not in line:
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3:
            continue
        left = parts[0].replace("import time:", "").strip()
        try:
            out.append((int(left), int(parts[1]), parts[2]))
        except ValueError:
            continue
    return out


def main() -> int:
    targets = sys.argv[1:] or ["matplotlib", "opentelemetry", "pandas", "kafka", "httpx"]
    proc = subprocess.run([sys.executable, "-X", "importtime", "-c",
                           "import brain.tool_registry"],
                          cwd=str(BASE), capture_output=True, text=True, errors="replace")
    data = rows(proc.stderr or "")
    print("modules in profile: %d" % len(data))
    for target in targets:
        index = next((i for i, r in enumerate(data)
                      if r[2] == target or r[2].startswith(target + ".")), None)
        if index is None:
            print("\n%s: NOT imported at boot (good)" % target)
            continue
        self_us, cum_us, name = data[index]
        print("\n%s: first entry %s (self %.2fs, cum %.2fs)"
              % (target, name, self_us / 1e6, cum_us / 1e6))
        print("  likely importer chain (larger cumulative, printed before):")
        shown = 0
        for back in range(index - 1, max(-1, index - 12), -1):
            s_us, c_us, n = data[back]
            if c_us > cum_us:
                print("    %8.3fs cum  %s" % (c_us / 1e6, n[:70]))
                shown += 1
                if shown >= 4:
                    break
        if not shown:
            print("    (no larger parent found in the window)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())