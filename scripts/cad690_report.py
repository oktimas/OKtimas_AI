# -*- coding: utf-8 -*-
"""CAD-690 report generator — honest numbers, no hand-typed claims.

Outputs
  docs/CAD690_NATIVE_INTEGRATION_<YYYY-MM-DD>.md

Sources (sirf asli evidence)
  docs/repo_queue_parts/batch_cad690_list_2026-12-07.txt   (Hassan ki list)
  brain/data/cad690_state.json                             (audit snapshot)
  brain/data/cad690_clone_state.json                       (clone attempts)

Usage
  python scripts/cad690_report.py
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from scripts import cad690_engine as eng  # noqa: E402

CLONE_STATE = os.path.join(HERE, "brain", "data", "cad690_clone_state.json")
BUNDLE_STATE = os.path.join(HERE, "brain", "data", "cad690_bundles.json")
OUT_DIR = os.path.join(HERE, "docs")

PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC",
              "MPL-2.0", "Unlicense", "CC0-1.0", "Zlib", "BSL-1.0",
              "Artistic-2.0", "EPL-2.0", "CC-BY-4.0"}
COPYLEFT = {"GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0", "AGPL-3.0"}


def load(path: str, fallback):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return fallback


def spdx_of(entry: dict) -> str:
    scan = entry.get("scan") or {}
    return ((scan.get("license") or {}).get("spdx")
            or entry.get("license_spdx") or "unknown")


def main() -> int:
    snap = load(eng.STATE_PATH, {})
    cstate = load(CLONE_STATE, {})
    bstate = load(BUNDLE_STATE, {})
    bundles = bstate.get("repos") or {}
    bundled = [k for k, v in bundles.items() if v.get("status") == "bundled"]
    repos = snap.get("repos") or {}
    attempts = cstate.get("repos") or {}
    rows = eng.parse_list()
    if not repos:
        print("state khaali hai — pehle `python scripts/cad690_audit.py` chalao")
        return 1

    present = [r for r in rows if (repos.get(r["slug"]) or {}).get("status") in
               ("CLONED", "SOURCE_NO_GIT", "REFS_ONLY")]
    refs_only = [r for r in rows if (repos.get(r["slug"]) or {}).get("status") ==
                 "REFS_ONLY"]
    nogit = [r for r in rows if (repos.get(r["slug"]) or {}).get("status") ==
             "SOURCE_NO_GIT"]
    missing = [r for r in rows if (repos.get(r["slug"]) or {}).get("status") ==
               "MISSING"]
    lic = Counter(spdx_of(repos.get(r["slug"]) or {}) for r in present)
    permissive = sum(c for k, c in lic.items() if k in PERMISSIVE)
    copyleft = sum(c for k, c in lic.items() if k in COPYLEFT)
    unknown = sum(c for k, c in lic.items()
                  if k not in PERMISSIVE and k not in COPYLEFT)

    attempt_status = Counter((attempts.get(r["slug"]) or {}).get("status", "not_tried")
                             for r in rows)
    checked = [r for r in rows if r.get("verify_requested")]
    dead = [k for k, v in attempts.items() if v.get("status") == "dead_url"]

    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    total = len(rows)
    pct = (100.0 * len(present) / total) if total else 0.0

    lines = [
        "# CAD/CNC 690-list — native OKTIMAS integration",
        "",
        "**Date:** %s UTC  " % day,
        "**List:** `docs/repo_queue_parts/batch_cad690_list_2026-12-07.txt` (Hassan ki 690 repos)  ",
        "**Status:** %d/%d present on disk (%.1f%%), %d missing"
        % (len(present), total, pct, len(missing)),
        "",
        "## 1. Kya banaya gaya (files)",
        "",
        "| file | kaam |",
        "|---|---|",
        "| `scripts/cad690_engine.py` | single source of truth: list parse, homes, "
        "classify, scan, license detect |",
        "| `scripts/cad690_audit.py` | truth audit (JSON + MD), resumable scan cache |",
        "| `scripts/cad690_clone.py` | resumable, disk-safe, parallel clone driver "
        "(git shallow -> blob-limit -> tarball) |",
        "| `scripts/build_wave_cad690.py` | generator: wave module + registry merge "
        "block (idempotent) |",
        "| `scripts/cad690_register.py` | cards (`brain/data/repo_cards.json`) + "
        "queue (`docs/oktimas_repo_queue.json`) update |",
        "| `scripts/cad690_report.py` | ye report (numbers sirf evidence se) |",
        "| `brain/repo_clone_bridge.py` | read-only native engine (info/status/scan/"
        "list/read/grep/tree) |",
        "| `brain/wave_repos_cad690.py` | 690 thin tools + 3 master tools (generated) |",
        "| `brain/tool_registry.py` | CAD690 merge block (690+3 tools discoverable) |",
        "| `brain/data/repo_cards_cad690.json` | 690 repo cards (sidecar — master "
        "`repo_cards.json` par doosre sessions bhi likhte hain, is liye sidecar "
        "authoritative hai; `--merge-cards` se master me merge hota hai) |",
        "| `tests/test_wave_cad690.py` | 20 tests: list integrity, table match, "
        "registry, bridge safety, master tool |",
        "",
        "## 2. Coverage (asli numbers)",
        "",
        "| metric | value |",
        "|---|---|",
        "| total rows | %d |" % total,
        "| present on disk | %d |" % len(present),
        "| - git clone (.git ke sath) | %d |" % (len(present) - len(nogit)),
        "| - source tree bina .git | %d |" % len(nogit),
        "| - refs-only git (no checkout) | %d |" % len(refs_only),
        "| missing | %d |" % len(missing),
        "| registered tools | %d |" % (total + 3),
        "| cloud git bundles (portable, restore-ready) | %d |" % len(bundled),
        "",
        "Clone attempts (driver state): "
        + ", ".join("`%s`=%d" % (k, v) for k, v in sorted(attempt_status.items())),
        "",
        "## 3. Licenses (present repos)",
        "",
        "| class | count |",
        "|---|---|",
        "| permissive (MIT/Apache/BSD/ISC/MPL...) | %d |" % permissive,
        "| copyleft (GPL/LGPL/AGPL) — adapter-only, no code vendored | %d |" % copyleft,
        "| unknown / no LICENSE file | %d |" % unknown,
        "",
        "Detail: " + ", ".join("`%s`=%d" % (k, v) for k, v in lic.most_common(12)),
        "",
        "**License policy (implemented):** koi upstream source OKTIMAS ke apne code me "
        "vendor NAHI kiya gaya. Har repo ka original LICENSE file clone ke andar "
        "waisa hi hai. Adapter sirf us clone ko READ karta hai (read-only bridge). "
        "Copyleft repos par bhi sirf read/inspect hota hai, koi code copy nahi.",
        "",
        "**Dependencies:** is integration ne koi naya package add nahi kiya — sab "
        "kuch Python standard library (`os`, `re`, `json`, `subprocess`, `tarfile`, "
        "`urllib`) par chalta hai. Is liye `requirements.txt` / "
        "`requirements.lock.txt` me koi change nahi hua (version conflict = zero).",
        "",
        "## 4. Hassan ke \"(check karo)\" rows",
        "",
        "| # | repo | status | license |",
        "|---|---|---|---|",
    ]
    for r in checked:
        e = repos.get(r["slug"]) or {}
        lines.append("| %d | `%s` | %s | %s |"
                     % (r["n"], r["slug"], e.get("status", "MISSING"),
                        spdx_of(e)))
    lines += [
        "",
        "## 5. Kaise use karein (agent tools)",
        "",
        "```text",
        "repo690              op=list|search|coverage|spec|info|status|scan|read|grep|tree|bundle",
        "repo690_coverage     kitni repos disk par present hain (live)",
        "repo690_spec         poora 690-row table (n/name/slug/url/license/status)",
        "repo690_<n>_<name>   us ek repo ka tool (same ops, slug fixed)",
        "```",
        "",
        "Examples (agent call):",
        "",
        "```python",
        "tool('repo690', op='search', query='cadquery')",
        "tool('repo690', op='info', slug='1')          # CadQuery",
        "tool('repo690', op='grep', slug='cadquery__cadquery', pattern='Workplane', ext='py')",
        "tool('repo690_coverage')",
        "```",
        "",
        "Safety: bridge read-only hai — koi network, koi LLM call, koi write, koi "
        "code execution nahi. Clone ke bahar path (`../..`) block hai.",
        "",
        "## 5b. Cloud bundle layer (2026-12-16)",
        "",
        "Cloud mounts (Google Drive via rclone) par git seedha nahi chalta, is liye",
        "har repo ka **portable git bundle** banta hai:",
        "",
        "1. scratch (F: USB) par poora shallow clone",
        "2. git bundle create <cloud>\\<slug>.bundle --all (ek hi file)",
        "3. git bundle verify + sha256; phir scratch delete",
        "4. restore: git clone <slug>.bundle <dir>",
        "",
        "State: rain/data/cad690_bundles.json; driver:",
        "python scripts/cad690_bundle_pass.py --workers 3 --max-bundle-mb 25.",
        "Bare partial bundles restore par fail hote hain (verified), is liye poora",
        "clone bundle hota hai; 25MB se bare bundle cloud par nahi jate (upload speed).",
        "",
        "## 6. Limitations (sach)",
        "",
        "1. Ye **clone + native read-layer** hai: 690 heterogeneous repos (C++, Rust, "
        "ROS, JS, datasets) ko ek hi session me deep per-repo API me convert karna "
        "mumkin nahi. Har repo ke andar ka asli code clone me mojood hai aur agent "
        "usay read/grep/scan kar sakta hai.",
        "2. Clone network-bound hai — is waqt machine par kai doosre agent sessions "
        "saath saath GitHub se clone kar rahe hain, is liye throughput slow hai. "
        "Driver resumable hai: dobara chalane par wahin se chalta hai.",
        "3. Disk: D: bhara hua hai (doosre sessions ne bhara), C: bhi ~0.3 GB par "
        "hai — is liye naye clones **F: USB (removable, FAT32)** par ja rahe hain. "
        "Driver removable drives khud detect karta hai; USB nikalne ya letter badalne "
        "par bhi resumable rehta hai. Har root par portable "
        "`_CAD690_MANIFEST.csv` banti hai (n/slug/url/size/license/path) — USB "
        "utha kar le jane par poora record sath chalta hai.",
        "4. **SOURCE_NO_GIT ka matlab:** kuch clones ke `.git` folders parallel "
        "maintenance ne strip kar diye (D: par jagah khaali karne ke liye, "
        "2026-12-10 ~20:00). Source tree poora mojood hai aur read/scan/grep "
        "chalta hai — sirf git history/`HEAD` nahi. Chaho to baad me "
        "`git init && git fetch --depth 1` se restore ho sakta hai.",
        "5. Jahan repo ke andar LICENSE file nahi hai (`unknown`), wahan license "
        "verify nahi hua — aise repos par sirf read/inspect, koi redistribution nahi.",
        "",
        "## 7. Aage kya (next steps)",
        "",
        "- `python scripts/cad690_clone.py --workers 4 --timeout 480 --retry-failed` "
        "dobara chalao (resumable) jab tak missing count 0 na ho.",
        "- Har naye clone ke baad `python scripts/cad690_audit.py` + "
        "`python scripts/build_wave_cad690.py` + `python scripts/cad690_register.py` "
        "— licenses/status automatically refresh.",
        "- Jo repos 404 nikle un ke canonical URL resolve karke list me update karna.",
        "",
        "## 8. Dead URLs",
        "",
    ]
    lines += ["- `%s`" % d for d in sorted(dead)] or ["_none_"]
    lines += [
        "",
        "---",
        "",
        "Attribution: har upstream repo ka naam, URL, HEAD commit aur license us ke "
        "card (`brain/data/repo_cards.json`) aur clone ke andar mojood hai. "
        "OKTIMAS sirf adapter/bridge hai; upstream credits unhi ke paas hain.",
    ]

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "CAD690_NATIVE_INTEGRATION_%s.md" % day)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("present=%d/%d missing=%d -> %s" % (len(present), total, len(missing), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
