"""Consume clipboard password -> rclone obscure -> update rclone.conf [mega].

Never prints the password or the obscured value. Clears the clipboard after use.
"""
import ctypes
import ctypes.wintypes as wt
import os
import re
import subprocess
import sys

RCLONE = r"D:\tools\rclone-v1.76.0-windows-amd64\rclone.exe"
CONF = os.path.join(os.environ["APPDATA"], "rclone", "rclone.conf")

u32 = ctypes.windll.user32
k32 = ctypes.windll.kernel32
CF_UNICODETEXT = 13

u32.GetClipboardData.restype = wt.HANDLE
k32.GlobalLock.restype = ctypes.c_void_p
k32.GlobalLock.argtypes = [wt.HANDLE]
k32.GlobalUnlock.argtypes = [wt.HANDLE]


def read_clipboard():
    if not u32.OpenClipboard(0):
        raise RuntimeError("OpenClipboard failed")
    try:
        h = u32.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return ""
        p = k32.GlobalLock(h)
        if not p:
            return ""
        try:
            return ctypes.wstring_at(p)
        finally:
            k32.GlobalUnlock(h)
    finally:
        u32.CloseClipboard()


def clear_clipboard():
    if not u32.OpenClipboard(0):
        return False
    try:
        u32.EmptyClipboard()
        return True
    finally:
        u32.CloseClipboard()


def obscure(password: str) -> str:
    r = subprocess.run(
        [RCLONE, "obscure", "-"],
        input=password.encode("utf-8"),
        capture_output=True,
    )
    if r.returncode != 0:
        raise RuntimeError("rclone obscure failed: " + r.stderr.decode("utf-8", "replace")[:200])
    return r.stdout.decode("utf-8").strip()


def main():
    pw = read_clipboard().rstrip("\r\n\x00")
    if len(pw) < 4:
        print("ERROR: clipboard empty/short, password not captured")
        return 2
    print(f"clipboard password length: {len(pw)}")

    ob = obscure(pw)
    del pw
    if not ob:
        print("ERROR: obscure returned empty")
        return 3
    print(f"obscured value length: {len(ob)}")

    with open(CONF, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    out, in_mega, changed = [], False, False
    for line in lines:
        if line.strip().startswith("["):
            in_mega = line.strip() == "[mega]"
            out.append(line)
            continue
        if in_mega and re.match(r"^\s*pass\s*=", line):
            out.append("pass = " + ob)
            changed = True
            continue
        if in_mega and re.match(r"^\s*2fa\s*=", line):
            continue  # drop stale 2fa placeholder
        out.append(line)

    if not changed:
        print("ERROR: no pass= line found in [mega]")
        return 4

    with open(CONF, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out).rstrip("\n") + "\n")

    print("cleared clipboard:", clear_clipboard())
    print("config updated:", CONF)
    return 0


if __name__ == "__main__":
    sys.exit(main())
