#!/usr/bin/env python3
"""Put real upstream SOURCE into the 15 GB cloud drives as verified git bundles.

Why bundles: the CLOUDSTORE X mounts are rclone (measured 0.23–5.1 MB/s) and a
git working tree is tens of thousands of small files, so a direct clone there
would take hours per repo. A `git bundle` is ONE file per repo, so it crosses the
network once and can be cloned back later in one command:

    git clone K:\\OKTIMAS_SRC_BUNDLES\\pytorch__pytorch.bundle pytorch

Pipeline per repo (resumable, one repo in flight):
  1. skip if a verified bundle already exists on any target drive
  2. `git clone --depth 1 --single-branch` into a LOCAL temp dir on D:
  3. `git bundle create <name>.bundle --all`
  4. `git bundle verify` before it counts
  5. move it to the emptiest target drive, record size + HEAD, delete the temp clone

Targets are tried in order of free space; the run stops before a drive is full.

Run:  python scripts/source_bundles_to_cloud.py --dry-run
      python scripts/source_bundles_to_cloud.py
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
STATE = ROOT / "repo_sync" / "state" / "source_bundles.json"
TMP = Path(r"D:\_oktimas_bundle_tmp")
TARGET_ROOT = "OKTIMAS_SRC_BUNDLES"
TARGET_DRIVES = ("K:", "L:", "H:", "I:", "N:", "P:")
LOCAL_FLOOR_GB = 2.0
REMOTE_FLOOR_GB = 0.8

# highest mission value first (agent/LLM + framework stack), sizes from the
# GitHub API recorded in empire_batch_650j_url_check.json
PRIORITY = (
    "huggingface/transformers",
    "ggml-org/llama.cpp",
    "langchain-ai/langchain",
    "vllm-project/vllm",
    "ollama/ollama",
    "browser-use/browser-use",
    "fastapi/fastapi",
    "shadcn-ui/ui",
    "d3/d3",
    "excalidraw/excalidraw",
    "tailwindlabs/tailwindcss",
    "tauri-apps/tauri",
    "immich-app/immich",
    "microsoft/playwright",
    "neovim/neovim",
    "langgenius/dify",
    "open-webui/open-webui",
    "n8n-io/n8n",
    "kubernetes/kubernetes",
    "pytorch/pytorch",
    "tensorflow/tensorflow",
)


def free_gb(drive: str) -> float:
    try:
        return shutil.disk_usage(drive + "\\").free / (1024 ** 3)
    except OSError:
        return 0.0


def run(cmd: list[str], cwd: Path | None = None, timeout: int = 3600) -> tuple[int, str]:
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


def bundle_name(slug: str) -> str:
    return slug.replace("/", "__") + ".bundle"


def find_existing(name: str) -> Path | None:
    for drive in TARGET_DRIVES:
        p = Path(drive + "\\" + TARGET_ROOT + "\\" + name)
        if p.exists() and p.stat().st_size > 0:
            return p
    return None


def pick_target(need_gb: float) -> str | None:
    best, best_free = None, 0.0
    for drive in TARGET_DRIVES:
        f = free_gb(drive)
        if f >= need_gb + REMOTE_FLOOR_GB and f > best_free:
            best, best_free = drive, f
    return best


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default="", help="comma separated subset")
    args = ap.parse_args()

    wanted = [s.strip() for s in args.only.split(",") if s.strip()] or list(PRIORITY)
    state = {"updated": "", "repos": {}}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            pass

    print("drives:", ", ".join(f"{d} {free_gb(d):.1f}GB" for d in TARGET_DRIVES))
    print(f"repos queued: {len(wanted)}  local temp: {TMP}")

    done = skipped = failed = 0
    for i, slug in enumerate(wanted, 1):
        name = bundle_name(slug)
        existing = find_existing(name)
        if existing and existing.stat().st_size > 0:
            skipped += 1
            state["repos"][slug] = {**state["repos"].get(slug, {}),
                                    "status": "present",
                                    "path": str(existing),
                                    "size_mb": round(existing.stat().st_size / 2**20, 1)}
            print(f"  [{i}/{len(wanted)}] {slug:38s} already bundled "
                  f"({existing.stat().st_size / 2**20:.0f} MB)")
            continue
        if args.dry_run:
            print(f"  [{i}/{len(wanted)}] {slug:38s} would clone+bundle")
            continue
        if free_gb("D:") < LOCAL_FLOOR_GB:
            print(f"  stop: D: free {free_gb('D:'):.2f} GB < floor {LOCAL_FLOOR_GB}")
            break

        TMP.mkdir(parents=True, exist_ok=True)
        work = TMP / slug.replace("/", "__")
        shutil.rmtree(work, ignore_errors=True)
        t0 = time.time()
        code, out = run(["git", "-c", "credential.helper=", "clone", "--depth", "1",
                         "--single-branch", "--no-tags",
                         f"https://github.com/{slug}.git", str(work)], timeout=5400)
        if code != 0:
            failed += 1
            state["repos"][slug] = {"status": "clone-failed", "code": code, "error": out[-200:]}
            print(f"  [{i}/{len(wanted)}] {slug:38s} CLONE FAILED {out[-90:]}")
            shutil.rmtree(work, ignore_errors=True)
            continue

        _c, head = run(["git", "-C", str(work), "rev-parse", "HEAD"])
        bundle_local = TMP / name
        code, out = run(["git", "-C", str(work), "bundle", "create",
                         str(bundle_local), "--all"], timeout=3600)
        if code != 0 or not bundle_local.exists():
            failed += 1
            state["repos"][slug] = {"status": "bundle-failed", "error": out[-200:]}
            print(f"  [{i}/{len(wanted)}] {slug:38s} BUNDLE FAILED {out[-90:]}")
            shutil.rmtree(work, ignore_errors=True)
            continue

        code, out = run(["git", "-C", str(work), "bundle", "verify", str(bundle_local)])
        if code != 0:
            failed += 1
            state["repos"][slug] = {"status": "verify-failed", "error": out[-200:]}
            print(f"  [{i}/{len(wanted)}] {slug:38s} VERIFY FAILED")
            shutil.rmtree(work, ignore_errors=True)
            bundle_local.unlink(missing_ok=True)
            continue

        size_gb = bundle_local.stat().st_size / 2**30
        drive = pick_target(size_gb)
        if not drive:
            print(f"  stop: no target drive has {size_gb:.1f} GB free")
            shutil.rmtree(work, ignore_errors=True)
            bundle_local.unlink(missing_ok=True)
            break
        dest_dir = Path(drive + "\\" + TARGET_ROOT)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / name
        shutil.move(str(bundle_local), str(dest))
        took = time.time() - t0
        done += 1
        state["repos"][slug] = {"status": "bundled", "path": str(dest),
                                "size_mb": round(dest.stat().st_size / 2**20, 1),
                                "head": head, "seconds": round(took, 1),
                                "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        print(f"  [{i}/{len(wanted)}] {slug:38s} -> {dest} "
              f"({dest.stat().st_size / 2**20:.0f} MB, {took:.0f}s)")
        shutil.rmtree(work, ignore_errors=True)
        state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")

    state["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    print(f"\nbundled {done} | already present {skipped} | failed {failed}")
    print(f"state: {STATE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
