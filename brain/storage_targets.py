"""Where OKTIMAS stores large external artefacts (repo clones / source snapshots).

Hassan's rule (2026-12-15): C: aur D: par repo data nahi.  The real capacity is
the nine CloudStoreX Google Drive remotes (15 GB each).  They are normally
mounted on drive letters, but a stale WinFsp mount point can block a letter
(`STATUS_OBJECT_NAME_COLLISION`) and WinFsp.Launcher cannot be restarted without
admin rights — so `scripts/mount_cloud.cmd` can also mount each remote into a
directory, and this module resolves whichever form is alive.

Public API:
    cloud_roots()   -> [(label, Path)] of live mount roots, in priority order
    repo_dirs()     -> [Path] of every <root>/OKTIMAS_REPOS that exists
    detect_dirs()   -> repo_dirs() + local legacy clone folders (read-only use)
    capacity()      -> {label: free bytes}
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Dict, List, Tuple

# remote -> (drive letter, mount directory, priority)
REMOTES: Tuple[Tuple[str, str, str], ...] = (
    ("gdrive8", "T", r"C:\oktmount\t"),
    ("gdrive7", "U", r"C:\oktmount\u"),
    ("gdrive6", "V", r"C:\oktmount\v"),
    ("gdrive5", "W", r"C:\oktmount\w"),
    ("gdrive2", "X", r"C:\oktmount\x"),
    ("gdrive3", "Y", r"C:\oktmount\y"),
    ("gdrive4", "Z", r"C:\oktmount\z"),
    ("gdrive9", "S", r"C:\oktmount\s"),
    ("gdrive", "G", r"C:\oktmount\g"),
)

FOLDER = "OKTIMAS_REPOS"

# local folders earlier batches used (detected, never written by this batch)
LOCAL_DETECT = (
    "F:/OKTIMAS_REPOS",
    "D:/OKTIMAS_REPOS",
    "C:/OKTIMAS_REPOS",
    "C:/OKTIMAS_REPOS_948",
)


def _free(path: Path) -> int:
    probe = path
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    try:
        return shutil.disk_usage(str(probe)).free
    except Exception:
        return 0


def cloud_roots() -> List[Tuple[str, Path]]:
    """Live mount roots (letter form preferred, directory form as fallback)."""
    out: List[Tuple[str, Path]] = []
    for remote, letter, directory in REMOTES:
        for candidate in (Path(letter + ":/"), Path(directory)):
            try:
                if candidate.exists():
                    out.append((remote + ":" + str(candidate), candidate))
                    break
            except Exception:
                continue
    return out


def repo_dirs() -> List[Path]:
    """<root>/OKTIMAS_REPOS for every live root (created when writing)."""
    return [root / FOLDER for _, root in cloud_roots()]


def detect_dirs() -> List[Path]:
    dirs = list(repo_dirs())
    for item in LOCAL_DETECT:
        path = Path(item)
        if path.exists():
            dirs.append(path)
    return dirs


def capacity(use_remote_quota: bool = True) -> Dict[str, int]:
    """Free bytes per live root.

    A directory mount sits on C:, so the local stat says "C: free" for all nine
    remotes.  The truth is each remote's own Google Drive quota, asked with
    `rclone about` and cached for a minute.
    """
    out: Dict[str, int] = {}
    for label, root in cloud_roots():
        if use_remote_quota:
            remote = label.split(":")[0]
            value = _quota(remote)
            if value:
                out[label] = value
                continue
        out[label] = _free(root)
    return out


_QUOTA: Dict[str, tuple] = {}


def _quota(remote: str) -> int:
    """Free bytes reported by `rclone about` (60 s cache, never raises)."""
    import time

    cached = _QUOTA.get(remote)
    if cached and time.time() - cached[1] < 60:
        return cached[0]
    base = Path(r"C:\Users\Ibm\AppData\Local\Programs\CloudStoreX")
    rclone = base / "tools" / "rclone" / "rclone.exe"
    conf = Path(os.environ.get("LOCALAPPDATA", "")) / "CloudStoreX" / "rclone.conf"
    if not rclone.exists() or not conf.exists():
        return 0
    import subprocess

    env = dict(os.environ)
    env["RCLONE_PASSWORD_COMMAND"] = '"%s" secret emit-config-pass' % (base / "cpx.exe")
    try:
        proc = subprocess.run([str(rclone), "--config", str(conf), "about", remote + ":"],
                              capture_output=True, text=True, env=env, timeout=90)
    except Exception:
        return 0
    free = 0
    for line in (proc.stdout or "").splitlines():
        if line.lower().startswith("free:"):
            text = line.split(":", 1)[1].strip().split()[0]
            unit = line.split(":", 1)[1].strip().split()[1].lower() if len(line.split()) > 2 else "b"
            try:
                value = float(text)
            except ValueError:
                continue
            multiplier = {"b": 1, "kib": 1024, "mib": 1024 ** 2, "gib": 1024 ** 3,
                          "tib": 1024 ** 4, "ki": 1024, "mi": 1024 ** 2,
                          "gi": 1024 ** 3, "ti": 1024 ** 4}.get(unit, 1)
            free = int(value * multiplier)
            break
    _QUOTA[remote] = (free, time.time())
    return free


def free_for(repo_dir: Path) -> int:
    """Free bytes for one repo folder — the remote's quota, not C:'s disk."""
    text = str(repo_dir).rstrip("\\/").lower()
    for remote, letter, directory in REMOTES:
        if text.startswith(str(directory).lower()) or text.startswith(letter.lower() + ":"):
            value = _quota(remote)
            if value:
                return value
            break
    return _free(repo_dir)


def tool_storage(op: str = "status") -> Dict[str, object]:
    """Agent-facing view of OKTIMAS artefact storage (status | mounts | quotas)."""
    mode = str(op or "status").strip().lower()
    roots = cloud_roots()
    caps = capacity()
    if mode in ("mounts", "list"):
        return {"ok": True, "mounts": [{"label": label, "path": str(root)}
                                       for label, root in roots]}
    if mode in ("quotas", "free"):
        return {"ok": True, "free_gb": {k.split(":")[0]: round(v / 1e9, 1)
                                        for k, v in caps.items()},
                "total_free_gb": round(sum(caps.values()) / 1e9, 1)}
    live = [p for p in repo_dirs() if p.exists()]
    return {"ok": True, "roots": len(roots), "repo_dirs": len(live),
            "total_free_gb": round(sum(caps.values()) / 1e9, 1),
            "note": "C: aur D: par repo data nahi — cloud remotes only",
            "apis": ["cloud_roots", "repo_dirs", "detect_dirs", "capacity", "free_for"]}


__all__ = ["REMOTES", "FOLDER", "cloud_roots", "repo_dirs", "detect_dirs",
           "capacity", "free_for", "tool_storage"]
