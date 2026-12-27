"""Safe temp/cache cleanup for the OKTIMAS workspace.

Only removes regenerable junk:
  - files under %LOCALAPPDATA%\\Temp older than --older-than hours
  - %LOCALAPPDATA%\\oktimas_test_tmp (test runner scratch)
  - npm cache

Never touches user documents, installed apps, project files, or secrets.
Dry-run by default; pass --apply to actually delete.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import time

LOCAL = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")


def _size(path):
    total = 0
    for dp, _dn, fn in os.walk(path, onerror=lambda e: None):
        for f in fn:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return total


def _walk_old(root, cutoff, apply):
    n = 0
    freed = 0
    for dp, dn, fn in os.walk(root, onerror=lambda e: None):
        for f in fn:
            p = os.path.join(dp, f)
            try:
                st = os.stat(p)
                if st.st_mtime > cutoff:
                    continue
                if apply:
                    os.remove(p)
                n += 1
                freed += st.st_size
            except OSError:
                pass
    return n, freed


def _rmtree(path, apply):
    if not os.path.isdir(path):
        return 0, 0
    size = _size(path)
    n = sum(len(fn) for _dp, _dn, fn in os.walk(path, onerror=lambda e: None))
    if apply:
        shutil.rmtree(path, ignore_errors=True)
    return n, size


def _pid_alive(pid):
    """Is the process alive? — Windows-safe.

    `os.kill(pid, 0)` is the POSIX idiom and this file is run on Windows, where
    `os.kill` maps to TerminateProcess: signal 0 would KILL the target. So the
    check goes through kernel32 and, if that is unavailable or refuses, the
    answer is "alive" — never delete what we cannot prove is dead.
    """
    if pid <= 0:
        return False
    if os.name != "nt":
        try:
            os.kill(pid, 0)
            return True
        except (OSError, AttributeError):
            return False
    try:
        import ctypes
        from ctypes import wintypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            # access denied usually means the process EXISTS under another user
            return ctypes.get_last_error() == 5
        try:
            code = wintypes.DWORD()
            if not k32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return True
            return code.value == STILL_ACTIVE
        finally:
            k32.CloseHandle(handle)
    except Exception:  # noqa: BLE001
        return True


def _active_pids():
    """PIDs that currently hold a test scratch dir AND are actually running.

    A stale dir must not protect itself: an earlier version collected the PID
    from every `run_<pid>_` name without checking it, so `run_999999_1` would
    have looked "live" forever and never been cleaned.
    """
    pids = set()
    for entry in _scratch_entries(("oktimas_test_tmp", "oktimas_runs")):
        name = os.path.basename(entry)
        if name.startswith("run_"):
            tail = name[4:].split("_", 1)[0]
            if tail.isdigit():
                pid = int(tail)
                if _pid_alive(pid):
                    pids.add(pid)
    return pids


def _scratch_entries(roots):
    local = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    for root in roots:
        path = os.path.join(local, root)
        if not os.path.isdir(path):
            continue
        for entry in os.scandir(path):
            yield entry.path


def _clean_scratch(root_names, cutoff, apply):
    """Delete only STALE scratch, never a directory a live test run owns.

    The 2026-12-16 regression lost 231 tests because this script used to
    `rmtree` the whole `oktimas_test_tmp` folder while another session's suite
    was running inside it. A test scratch dir is now removed only when it is
    older than the cutoff AND its `run_<pid>_` process is gone.
    """
    local = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    alive = _active_pids()
    n = freed = kept_live = 0
    for name in root_names:
        path = os.path.join(local, name)
        if not os.path.isdir(path):
            continue
        for entry in list(os.scandir(path)):
            try:
                base = os.path.basename(entry.path)
                pid = None
                if base.startswith("run_") and base[4:].split("_", 1)[0].isdigit():
                    pid = int(base[4:].split("_", 1)[0])
                if pid is not None and (pid in alive):
                    kept_live += 1
                    continue
                if entry.stat().st_mtime > cutoff:
                    continue
                if entry.is_dir(follow_symlinks=False):
                    cnt, sz = _rmtree(entry.path, apply)
                else:
                    sz = entry.stat().st_size
                    cnt = 1
                    if apply:
                        os.remove(entry.path)
                n += cnt
                freed += sz
            except OSError:
                pass
    if kept_live:
        print("kept %d scratch dir(s) owned by a live test run" % kept_live)
    return n, freed


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--older-than", type=float, default=24.0)
    args = ap.parse_args(argv)

    cutoff = time.time() - args.older_than * 3600
    rows = []

    n, sz = _walk_old(os.path.join(LOCAL, "Temp"), cutoff, args.apply)
    rows.append(("Temp (stale > %.0fh)" % args.older_than, n, sz))

    n, sz = _clean_scratch(("oktimas_test_tmp", "oktimas_runs"), cutoff, args.apply)
    rows.append(("test scratch (stale + no live run)", n, sz))

    for name in ("npm-cache",):
        n, sz = _rmtree(os.path.join(LOCAL, name), args.apply)
        rows.append((name, n, sz))

    mode = "APPLIED" if args.apply else "DRY-RUN (nothing deleted)"
    print("=== %s ===" % mode)
    total_n = total_sz = 0
    for name, n, sz in rows:
        print("%-34s %7.2f MB %6d files" % (name, sz / 2**20, n))
        total_n += n
        total_sz += sz
    print("-" * 60)
    print("%-34s %7.2f MB %6d files" % ("TOTAL", total_sz / 2**20, total_n))

    u = shutil.disk_usage("C:/")
    print("\nC: free now %.2f GB" % (u.free / 2**30))
    if args.apply:
        print("C: expected after: %.2f GB" % ((u.free + total_sz) / 2**30))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
