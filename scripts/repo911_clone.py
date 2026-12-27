#!/usr/bin/env python
"""repo911 clone planner/executor â€” tiered cloning inside a hard disk budget.

Disk reality (measured 2026-12-10): D: 22.9 GB free, C: 6.6 GB free.
911 repos include monsters (chromium, WebKit, V8, gcc, blender, godot,
flutter, dart, dotnet/runtime â€¦). Cloning them all is neither possible nor
useful, so this tool assigns each repo a tier from its *measured* GitHub size:

    A  <= 60 MB      git clone --depth 1
    B  <= 400 MB     git clone --depth 1 --filter=blob:none
    C  <= 2 GB       blobless + sparse checkout (docs/manifests only)
    D  >  2 GB       metadata only â€” no clone (README/LICENSE via API record)
    X  deny-list     metadata only, whatever the size (browser engines, toolchains)
    Z  already here  skipped

Budget: never start a clone that would leave less than --min-free-gb free.

Usage
-----
    python scripts/repo911_clone.py --plan              # write docs/repo911/CLONE_PLAN.json
    python scripts/repo911_clone.py --plan --apply      # actually clone (needs UPSTREAM.json)
    python scripts/repo911_clone.py --plan --apply --only 13,106,107
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "docs" / "repo911" / "MANIFEST.json"
UPSTREAM = ROOT / "docs" / "repo911" / "UPSTREAM.json"
PLAN = ROOT / "docs" / "repo911" / "CLONE_PLAN.json"
LOG_DIR = ROOT / "docs" / "repo911"

CLONE_ROOT = Path(os.environ.get("OKTIMAS_REPO911_CLONE_ROOT", "G:/OKTIMAS_REPOS_911"))
# Existing clones are honoured wherever they already live (Hassan: consolidate later).
SEARCH_ROOTS = [CLONE_ROOT, Path("F:/OKTIMAS_REPOS_911"), Path("F:/OKTIMAS_REPOS"),
                Path("G:/OKTIMAS_REPOS"), Path("D:/OKTIMAS_REPOS")]

# Repos whose clone is never worth the disk for adapter purposes.
DENY = {
    "chromium__chromium", "webkit__webkit", "v8__v8", "gcc-mirror__gcc",
    "openjdk__jdk", "blender__blender", "godotengine__godot", "flutter__flutter",
    "dart-lang__sdk", "dotnet__runtime", "dotnet__roslyn", "llvm__llvm-project",
    "nvidia__cutlass", "nvidia__tensorrt", "nvidia__megatron-lm",
    "isaac-sim__isaacsim", "o3de__o3de", "cgal__cgal", "opencv__opencv",
    "paddlepaddle__paddle", "microsoft__typescript", "facebook__sapling",
    "kde__kstars", "nextcloud__server", "mamedev__mame", "libretro__retroarch",
}

TIER_LIMITS = [("A", 60), ("B", 400), ("C", 2048)]


def free_gb(path: Path) -> float:
    """Free space of the volume holding `path` (works before the dir exists)."""
    probe = path
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    try:
        return shutil.disk_usage(str(probe)).free / (1024 ** 3)
    except OSError:
        return 0.0


def existing_clones() -> set[str]:
    names: set[str] = set()
    for root in SEARCH_ROOTS:
        if root.is_dir():
            try:
                names |= {d.name.lower() for d in root.iterdir() if d.is_dir()}
            except OSError:
                pass
    return names


def tier_for(slug: str, size_kb: int) -> str:
    if slug in DENY:
        return "X"
    mb = size_kb / 1024
    for name, limit in TIER_LIMITS:
        if mb <= limit:
            return name
    return "D"


def git(*args: str, cwd: Path | None = None, timeout: int = 420) -> tuple[int, str]:
    cmd = ["git", *args]
    env = dict(os.environ)
    # never hang on a credential prompt: fail fast and let the caller park it
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "never"
    try:
        proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, timeout=timeout,
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=env)
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def _park_failure(dest: Path) -> None:
    """Never rmtree blindly â€” another agent may be cloning the same slug.

    A failed partial clone is renamed out of the way instead of deleted, so
    concurrent processes can never have their work destroyed by us.
    """
    if not dest.exists():
        return
    stamp = time.strftime("%Y%m%d_%H%M%S")
    try:
        dest.rename(dest.with_name(f"{dest.name}.failed-{stamp}"))
    except OSError:
        pass


def clone(repo: dict, tier: str) -> tuple[bool, str]:
    dest = CLONE_ROOT / repo["slug"]
    if dest.exists():
        return True, "already present"
    base = ["clone", "--depth", "1", "--single-branch", "--no-tags"]
    if tier in ("B", "C"):
        base += ["--filter=blob:none"]
    base += [repo["url"], str(dest)]
    code, out = git(*base, timeout=420)
    if code != 0:
        # one retry: partial-pack failures ("invalid index-pack output") are
        # usually transient USB/IO contention, and a blobless retry also works
        # on servers that reject filters.
        _park_failure(dest)
        retry = ["clone", "--depth", "1", "--single-branch", "--no-tags"]
        if tier in ("B", "C"):
            retry += ["--filter=blob:none"]
        retry += [repo["url"], str(dest)]
        code, out = git(*retry, timeout=420)
    if code != 0:
        _park_failure(dest)
        return False, out.strip().splitlines()[-1][:300] if out.strip() else f"git exit {code}"
    if tier == "C":
        # sparse: keep docs/manifests only â€” enough for index/probe adapters
        git("sparse-checkout", "init", "--cone", cwd=dest)
        git("sparse-checkout", "set", "README.md", "docs", "LICENSE", "COPYING", cwd=dest)
    return True, "cloned"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--min-free-gb", type=float, default=8.0)
    args = ap.parse_args()

    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    upstream = json.loads(UPSTREAM.read_text(encoding="utf-8")) if UPSTREAM.is_file() else {}
    have = existing_clones()
    only = {int(x) for x in args.only.replace(" ", "").split(",") if x} if args.only else set()

    plan = []
    for r in rows:
        up = upstream.get(str(r["number"]), {})
        if not up:
            tier = "?"          # unknown until verification finishes
        elif not up.get("exists"):
            tier = "!"          # upstream gone
        elif r["slug"] in have:
            tier = "Z"
        else:
            tier = tier_for(r["slug"], int(up.get("size_kb") or 0))
        plan.append({
            "number": r["number"],
            "slug": r["slug"],
            "url": r["url"],
            "category": r["category"],
            "size_kb": up.get("size_kb", 0),
            "tier": tier,
            "license_spdx": up.get("license_spdx", ""),
            "verify_flag": r.get("verify_flag", ""),
        })

    counts: dict[str, int] = {}
    for p in plan:
        counts[p["tier"]] = counts.get(p["tier"], 0) + 1
    planned_gb = sum(p["size_kb"] for p in plan if p["tier"] in ("A", "B", "C")) / (1024 ** 2)
    PLAN.write_text(json.dumps(plan, indent=1), encoding="utf-8")

    print(f"plan -> {PLAN}")
    print(f"tiers: {dict(sorted(counts.items()))}")
    print(f"clone-worthy upstream size: {planned_gb:.1f} GB Â· "
          f"free on {CLONE_ROOT.anchor or CLONE_ROOT}: {free_gb(CLONE_ROOT):.1f} GB")
    for tier in ("A", "B", "C", "D", "X", "Z", "?", "!"):
        sample = [p["slug"] for p in plan if p["tier"] == tier][:6]
        if sample:
            print(f"  {tier}: {counts[tier]:4}  e.g. {', '.join(sample)}")

    if not args.apply:
        return 0

    todo = [p for p in plan if p["tier"] in ("A", "B", "C") and (not only or p["number"] in only)]
    CLONE_ROOT.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / f"clone_log_{time.strftime('%Y%m%d_%H%M%S')}.txt"
    ok = fail = skipped = 0
    with log_path.open("w", encoding="utf-8") as log:
        for idx, p in enumerate(todo, 1):
            free = free_gb(CLONE_ROOT)
            need_gb = (p["size_kb"] / (1024 ** 2)) * 1.4
            if free - need_gb < args.min_free_gb:
                line = f"BUDGET-STOP free={free:.1f}GB need={need_gb:.2f}GB #{p['number']}"
                print(line); log.write(line + "\n"); break
            good, msg = clone(p, p["tier"])
            if good:
                ok += 1
            else:
                fail += 1
            line = f"{idx}/{len(todo)} {'OK ' if good else 'FAIL'} [{p['tier']}] #{p['number']} {p['slug']} :: {msg}"
            print(line); log.write(line + "\n"); log.flush()
    print(f"cloned={ok} failed={fail} skipped={skipped} log={log_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
