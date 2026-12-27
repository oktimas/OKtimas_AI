"""Make the 650-list source archive self-describing on the cloud drives.

The tarballs on the CloudStoreX remotes are useful only if someone can tell what
they are, which licence they carry and which list row they answer.  This script
writes that index next to them:

    <remote>:OKTIMAS_REPOS/_MANIFEST_650.json   machine-readable index
    <remote>:OKTIMAS_REPOS/_README_650.md       human-readable note + attribution

Facts come from the ledgers and from `rclone lsjson --hash`, so every row shows
what is really on the remote (size + provider hash), never an assumption.

    python scripts/index_snapshots_650.py
    python scripts/index_snapshots_650.py --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650 as ub  # noqa: E402

SNAP = ROOT / "brain" / "data" / "empire_batch_650_snapshots.json"
CLONES = ROOT / "brain" / "data" / "empire_batch_650_clones.json"
SPECS = ROOT / "brain" / "data" / "empire_specs.json"

BASE = Path(r"C:\Users\Ibm\AppData\Local\Programs\CloudStoreX")
RCLONE = BASE / "tools" / "rclone" / "rclone.exe"
CONF = Path(os.environ["LOCALAPPDATA"]) / "CloudStoreX" / "rclone.conf"
PASS_CMD = '"%s" secret emit-config-pass' % (BASE / "cpx.exe")
REMOTES = ["gdrive8", "gdrive7", "gdrive6", "gdrive5", "gdrive2",
           "gdrive3", "gdrive4", "gdrive9", "gdrive"]
FOLDER = "OKTIMAS_REPOS"
INDEX_REMOTE = "gdrive9"


def rclone(*args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    cmd = [str(RCLONE), "--config", str(CONF), *args]
    env = dict(os.environ)
    env["RCLONE_PASSWORD_COMMAND"] = PASS_CMD
    try:
        return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 1, "", "timeout")


def remote_index() -> dict:
    """name(lower) -> {remote, size, md5} for every tarball on every remote."""
    index: dict = {}
    for remote in REMOTES:
        proc = rclone("lsjson", "%s:%s" % (remote, FOLDER), "--files-only", "--hash")
        if proc.returncode != 0:
            print("  %-8s listing failed" % remote)
            continue
        try:
            items = json.loads(proc.stdout or "[]")
        except Exception:
            items = []
        for item in items:
            if not str(item.get("Name", "")).lower().endswith(".tar.gz"):
                continue
            index.setdefault(str(item["Name"]).lower(), {
                "remote": remote,
                "size": int(item.get("Size") or 0),
                "md5": item.get("Hashes", {}).get("md5", ""),
            })
        print("  %-8s %d tarballs" % (remote, sum(1 for i in items
                                                  if str(i.get("Name", "")).lower().endswith(".tar.gz"))))
    return index


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    index = remote_index()
    snap = {str(r["slug"]).lower(): r for r in json.loads(SNAP.read_text(encoding="utf-8"))}
    clones = {str(r["slug"]).lower(): r for r in json.loads(CLONES.read_text(encoding="utf-8"))}
    specs = {str(r.get("slug", "")).lower(): r for r in json.loads(SPECS.read_text(encoding="utf-8"))}

    entries = []
    covered = 0
    for row in ub.repo_rows():
        key = row["slug_lower"]
        name = key.replace("/", "__") + ".tar.gz"
        hit = index.get(name)
        spec = specs.get(key, {})
        clone = clones.get(key, {})
        record = {
            "num": row["num"],
            "slug": row["slug"],
            "name": row["name"],
            "domain": spec.get("domain", row["domain"]),
            "license": spec.get("license", "unverified"),
            "license_verified": bool(spec.get("license_verified", False)),
            "flag": row["flag"],
            "upstream": ("https://github.com/" + row["slug"]) if row["slug"] else "",
            "state": "missing",
            "snapshot": None,
            "git_clone": None,
        }
        if hit:
            record["state"] = "snapshot"
            record["snapshot"] = {"remote": hit["remote"],
                                  "path": "%s:%s/%s" % (hit["remote"], FOLDER, hit["name"] if "name" in hit else name),
                                  "bytes": hit["size"], "md5": hit["md5"]}
            covered += 1
        elif clone.get("status") == "cloned":
            record["state"] = "git-clone"
            record["git_clone"] = {"path": clone.get("path", ""),
                                   "commit": clone.get("commit", "")}
            covered += 1
        entries.append(record)

    manifest = {
        "list": ub.LIST_ID,
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "rows": len(ub.rows()),
        "repo_rows": len(ub.repo_rows()),
        "covered": covered,
        "storage": "CloudStoreX Google Drive remotes (%s), folder %s" % (", ".join(REMOTES), FOLDER),
        "note": "Snapshots are codeload.github.com/<slug>/tar.gz/HEAD of the default branch. "
                "No upstream source was ever merged into OKTIMAS code; the integrations are "
                "clean-room adapters and this archive is reference material only.",
        "entries": entries,
    }
    readme = ["# OKTIMAS repo archive — list #650", "",
              "Generated %s · %d of %d repo rows present." % (
                  manifest["generated"], covered, len(ub.repo_rows())), "",
              "Each `<owner>__<repo>.tar.gz` is the default-branch source snapshot of that",
              "GitHub repository (`codeload.github.com/<slug>/tar.gz/HEAD`).", "",
              "**Attribution / licence**: every repository keeps its own licence; the",
              "`license` field in `_MANIFEST_650.json` is the id OKTIMAS recorded from the",
              "GitHub API (or `unverified` where upstream publishes none). No upstream code",
              "was copied into OKTIMAS — the integrations are clean-room adapters over the",
              "public README/API contract.", "",
              "**Index**: `_MANIFEST_650.json` — one row per user-numbered repo with `num`,",
              "`slug`, `domain`, `license`, `state` (`snapshot` / `git-clone` / `missing`),",
              "remote path, byte size and the provider md5 when available.", ""]

    out_json = ROOT / "brain" / "data" / "empire_batch_650_archive_manifest.json"
    out_md = ROOT / "brain" / "data" / "empire_batch_650_archive_README.md"
    out_json.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    out_md.write_text("\n".join(readme), encoding="utf-8")
    print("manifest: %d entries, %d covered" % (len(entries), covered))
    if args.dry_run:
        return 0

    for source, name in ((out_json, "_MANIFEST_650.json"), (out_md, "_README_650.md")):
        target = "%s:%s/%s" % (INDEX_REMOTE, FOLDER, name)
        proc = rclone("copyto", str(source), target)
        print("%-18s -> %s (%s)" % (name, target, "ok" if proc.returncode == 0 else "FAILED"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
