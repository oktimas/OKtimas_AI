#!/usr/bin/env python3
"""Recreate real upstream source as verified git bundles — local staging + cloud push.

Measured reality on this machine (2026-12-19):
  * the "CLOUDSTORE X" drives (H: I: K: L: N: P:) are rclone mounts that appear
    and disappear — `os.path.isdir()` fails between runs;
  * local D: swings between 1.8 GB and 10.7 GB free as other sessions work;
  * C: has ~5 GB.

So the pipeline never assumes a mount is present:

  1. bundles are ALWAYS written to a local staging dir that exists (`C:`);
  2. after each bundle, every mounted cloud drive is probed with a real write
     test, and the bundle is COPIED to the drive with the most room;
  3. a staged bundle whose copy failed stays staged (`status: staged`) and is
     pushed by the next run — nothing is lost when a mount flaps.

Small, highest-value repos run first so progress is visible early.

Run:  python scripts/source_bundles_v2.py --dry-run
      python scripts/source_bundles_v2.py
      python scripts/source_bundles_v2.py --push-only
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "repo_sync" / "state" / "source_bundles_v2.json"
STAGE = Path(r"C:\OKTIMAS_SRC_BUNDLES")
TMP = Path(r"C:\_oktimas_bundle_tmp")
CLOUD_DRIVES = ("K:", "L:", "H:", "I:", "N:", "P:", "G:", "S:", "T:", "U:", "V:", "W:", "X:", "Y:", "Z:")
CLOUD_DIR = "OKTIMAS_SRC_BUNDLES"
LOCAL_FLOOR_GB = 0.9        # C: staging floor
BUNDLE_FLOOR_GB = 0.5       # leave room on a cloud drive

# small-first: the whole AI/agent + web stack that the agent actually reads
PRIORITY = (
    "browser-use/browser-use",      # 43 MB
    "d3/d3",                        # 58 MB
    "fastapi/fastapi",              # 59 MB
    "shadcn-ui/ui",                 # 75 MB
    "ollama/ollama",                # 101 MB
    "excalidraw/excalidraw",        # 110 MB
    "tailwindlabs/tailwindcss",     # 112 MB
    "tauri-apps/tauri",             # 113 MB
    "microsoft/playwright",         # 245 MB
    "immich-app/immich",            # 326 MB
    "neovim/neovim",                # 401 MB
    "vllm-project/vllm",            # 420 MB
    "ggml-org/llama.cpp",           # 540 MB
    "huggingface/transformers",     # 584 MB
    "langchain-ai/langchain",       # 634 MB
    "langgenius/dify",              # 777 MB
    "open-webui/open-webui",        # 980 MB
    "n8n-io/n8n",                   # 999 MB
    "kubernetes/kubernetes",        # 1533 MB
    "pytorch/pytorch",              # 1747 MB
    "tensorflow/tensorflow",        # 1434 MB
)


def free_gb(drive: str) -> float:
    try:
        return shutil.disk_usage(drive + "\\").free / (1024 ** 3)
    except OSError:
        return 0.0


def cloud_targets() -> list[tuple[str, float]]:
    """Mounted cloud drives that actually accept a write, with their free space."""
    out = []
    for drive in CLOUD_DRIVES:
        root = drive + "\\"
        try:
            if not os.path.isdir(root):
                continue
        except OSError:
            continue
        probe = Path(root) / ".oktimas_probe"
        try:
            probe.write_bytes(b"ok")
            probe.unlink(missing_ok=True)
        except OSError:
            continue
        out.append((drive, free_gb(drive)))
    out.sort(key=lambda kv: -kv[1])
    return out


def run(cmd: list[str], cwd: Path | None = None, timeout: int = 5400) -> tuple[int, str]:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_LFS_SKIP_SMUDGE"] = "1"
    try:
        p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env,
                           capture_output=True, text=True, timeout=timeout)
        return p.returncode, ((p.stderr or "") + (p.stdout or ""))[-500:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)[:200]


def bname(slug: str) -> str:
    return slug.replace("/", "__") + ".bundle"


def push(bundle: Path, state: dict, slug: str) -> None:
    """Copy a staged bundle to the roomiest mounted cloud drive (best effort)."""
    size_gb = bundle.stat().st_size / 2**30
    for drive, fg in cloud_targets():
        if fg < size_gb + BUNDLE_FLOOR_GB:
            continue
        dest_dir = Path(drive + "\\" + CLOUD_DIR)
        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / bundle.name
            shutil.copy2(bundle, dest)
            if dest.stat().st_size == bundle.stat().st_size:
                state["repos"][slug].update({"status": "bundled+cloud",
                                             "cloud": str(dest)})
                print(f"      pushed to {dest}")
                return
        except OSError as exc:
            print(f"      push to {drive} failed: {exc}")
    state["repos"][slug].update({"status": "staged"})
    print("      staged locally (no cloud mount with room right now)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--push-only", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    STAGE.mkdir(parents=True, exist_ok=True)
    state = {"updated": "", "stage": str(STAGE), "repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            pass
    state.setdefault("repos", {})

    print(f"stage: {STAGE}  (C: free {free_gb('C:'):.2f} GB, D: free {free_gb('D:'):.2f} GB)")
    clouds = cloud_targets()
    print("cloud mounts usable:", ", ".join(f"{d} {f:.1f}GB" for d, f in clouds) or "NONE")

    if args.push_only:
        for slug, meta in list(state["repos"].items()):
            b = Path(meta.get("stage_path", ""))
            if b.is_file():
                push(b, state, slug)
        STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
        return 0

    todo = list(PRIORITY)
    if args.limit:
        todo = todo[: args.limit]

    built = 0
    for i, slug in enumerate(todo, 1):
        staged = STAGE / bname(slug)
        meta = state["repos"].get(slug, {})
        if staged.is_file() and staged.stat().st_size > 0:
            print(f"  [{i}/{len(todo)}] {slug:34s} staged already "
                  f"({staged.stat().st_size / 2**20:.0f} MB)")
            meta.update({"status": meta.get("status", "staged"), "stage_path": str(staged),
                         "size_mb": round(staged.stat().st_size / 2**20, 1)})
            state["repos"][slug] = meta
            if not meta.get("cloud"):
                push(staged, state, slug)
            continue
        if args.dry_run:
            print(f"  [{i}/{len(todo)}] {slug:34s} would clone+bundle")
            continue
        if free_gb("C:") < LOCAL_FLOOR_GB:
            print(f"  stop: C: free {free_gb('C:'):.2f} GB below floor")
            break

        TMP.mkdir(parents=True, exist_ok=True)
        work = TMP / slug.replace("/", "__")
        shutil.rmtree(work, ignore_errors=True)
        t0 = time.time()
        code, out = run(["git", "-c", "credential.helper=", "clone", "--depth", "1",
                         "--single-branch", "--no-tags",
                         f"https://github.com/{slug}.git", str(work)])
        if code != 0:
            state["repos"][slug] = {"status": "clone-failed", "error": out[-200:]}
            print(f"  [{i}/{len(todo)}] {slug:34s} CLONE FAILED {out[-80:]}")
            shutil.rmtree(work, ignore_errors=True)
            STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
            continue
        _c, head = run(["git", "-C", str(work), "rev-parse", "HEAD"])
        local_bundle = TMP / bname(slug)
        code, out = run(["git", "-C", str(work), "bundle", "create", str(local_bundle), "--all"])
        if code != 0 or not local_bundle.exists():
            state["repos"][slug] = {"status": "bundle-failed", "error": out[-200:]}
            print(f"  [{i}/{len(todo)}] {slug:34s} BUNDLE FAILED {out[-80:]}")
            shutil.rmtree(work, ignore_errors=True)
            STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
            continue
        code, out = run(["git", "-C", str(work), "bundle", "verify", str(local_bundle)])
        if code != 0:
            state["repos"][slug] = {"status": "verify-failed", "error": out[-200:]}
            print(f"  [{i}/{len(todo)}] {slug:34s} VERIFY FAILED")
            shutil.rmtree(work, ignore_errors=True)
            local_bundle.unlink(missing_ok=True)
            STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
            continue
        shutil.move(str(local_bundle), str(staged))
        shutil.rmtree(work, ignore_errors=True)
        built += 1
        state["repos"][slug] = {"status": "staged", "stage_path": str(staged),
                                "size_mb": round(staged.stat().st_size / 2**20, 1),
                                "head": head, "seconds": round(time.time() - t0, 1),
                                "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        print(f"  [{i}/{len(todo)}] {slug:34s} -> {staged.name} "
              f"({staged.stat().st_size / 2**20:.0f} MB, {time.time() - t0:.0f}s)")
        push(staged, state, slug)
        state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")

    state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    status = {}
    for meta in state["repos"].values():
        status[meta.get("status", "?")] = status.get(meta.get("status", "?"), 0) + 1
    print(f"\nbuilt {built} | status: {status}")
    print(f"state: {STATE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
