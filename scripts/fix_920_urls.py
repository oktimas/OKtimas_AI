#!/usr/bin/env python3
"""Repair the 31 upstream slugs of list #920 that GitHub returned 404 for.

Method: for each broken row a short list of *candidate* upstreams is tried, and a
candidate is accepted only when the host itself confirms it:

    GitHub   HTTP HEAD 200 on https://github.com/<candidate>
    GitLab   GET https://gitlab.com/api/v4/projects/<urlencoded> -> JSON with id
    other    LEFT UNCONFIRMED (never guessed)

The user's list file is never rewritten (numbering and slugs stay Hassan's words);
the honest correction lives on the manifest row as `canonical_slug` /
`canonical_url`, so the generated module, tool and memory namespace stay stable.

    python scripts/fix_920_urls.py --dry-run
    python scripts/fix_920_urls.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
REPORT = ROOT / "repo_sync" / "state" / "url_repair_920.json"
UA = "Mozilla/5.0 (compatible; OKTIMAS-repo-audit/1.0)"

# broken slug -> candidate upstreams (GitHub unless prefixed with "gitlab:")
CANDIDATES: dict[str, list[str]] = {
    "MVAPICH/mvapich2": ["MVAPICH/mvapich"],
    "ParaTools/tau2": ["ParaToolsInc/Tau", "ParaTools/TAU"],
    "Scalasca/scalasca": ["Score-P/scorep"],
    "Score-P/vampir": [],                       # Vampir is proprietary
    "ScilabConsortium/mumps": ["mumps-solver/mumps"],
    "palabos/palabos": ["gitlab:palabos/palabos"],
    "JCSDA/jedi": ["JCSDA/jedi-bundle", "JCSDA/jedi-stack"],
    "poliastro/pyorbital": ["pytroll/pyorbital"],
    "MyersResearchGroup/relate": [],
    "UIUC-PPL/namd": ["UIUC-PPL/NAMD", "gitlab:namd/namd"],
    "siesta-project/siesta": ["gitlab:siesta-project/siesta"],
    "BerkeleyGW/BerkeleyGW": ["BerkeleyGW/berkeleygw"],
    "daltonproject/dalton": ["gitlab:daltonproject/dalton"],
    "OpenMolcas/OpenMolcas": ["gitlab:Molcas/OpenMolcas"],
    "Genesis-EmbodiedAI/Genesis": ["Genesis-Embodied-AI/Genesis"],
    "google-deepmind/mujoco_mjx": ["google-deepmind/mujoco"],
    "Stable-Baselines-Team/sb3-contrib": ["Stable-Baselines-Team/stable-baselines3-contrib"],
    "proroklab/VMAS": ["proroklab/VectorizedMultiAgentSimulator"],
    "leondz/scrubadub": ["LeapBeyond/scrubadub"],
    "unitaryai/toxic-bert": ["unitary/toxic-bert"],
    "microsoft/Florence-2": ["microsoft/Florence-2-large", "microsoft/Florence-2-base"],
    "sbtinlake/aiomqtt": ["empicano/aiomqtt"],
    "python-snap7/python-snap7": ["gijzelaerr/python-snap7"],
    "i3visio/osrframework": ["lockfale/OSINT-Framework"],
    "Dreamacro/clash": [],                      # deleted; successor is MetaCubeX/mihomo (row 364)
    "BeeGFS/beegfs": ["ThinkParQ/beegfs"],
    "asv-runner/asv": ["airspeed-velocity/asv"],
    "funkwhale/funkwhale": ["gitlab:funkwhale/funkwhale"],
    "automatisch-io/automatisch": ["automatisch/automatisch"],
    "achillean/shodan": [],                     # CLI wrapper; shodan-python already row 764
    "FusionAuth/fusionauth": ["FusionAuth/fusionauth-containers"],
}


def head_ok(url: str, timeout: int = 15) -> bool:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= resp.status < 300
    except urllib.error.HTTPError:
        return False
    except Exception:  # noqa: BLE001
        return False


def gitlab_exists(slug: str, timeout: int = 15) -> bool:
    api = "https://gitlab.com/api/v4/projects/" + urllib.parse.quote(slug, safe="")
    req = urllib.request.Request(api, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8", "replace"))
            return bool(payload.get("id"))
    except Exception:  # noqa: BLE001
        return False


def verify(candidate: str) -> tuple[bool, str]:
    if candidate.startswith("gitlab:"):
        slug = candidate.split(":", 1)[1]
        return gitlab_exists(slug), f"https://gitlab.com/{slug}"
    return head_ok(f"https://github.com/{candidate}"), f"https://github.com/{candidate}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}

    rows: list[dict] = []
    for slug, candidates in CANDIDATES.items():
        spec = by_slug.get(slug.lower())
        if spec is None:
            continue
        fixed = None
        for candidate in candidates:
            ok, url = verify(candidate)
            if ok:
                fixed = {"candidate": candidate, "url": url}
                break
        rows.append({"slug": slug, "num": spec.get("user_num"),
                     "fixed": fixed, "tried": candidates})

    repaired = [r for r in rows if r["fixed"]]
    unresolved = [r for r in rows if not r["fixed"]]
    print(f"rows considered: {len(rows)} | repaired: {len(repaired)} | unresolved: {len(unresolved)}")
    for r in repaired:
        print(f"  FIX  {r['slug']:<38} -> {r['fixed']['candidate']}")
    for r in unresolved:
        print(f"  OPEN {r['slug']:<38} candidates={r['tried']}")

    if args.dry_run:
        return 0

    for r in repaired:
        spec = by_slug.get(r["slug"].lower())
        if spec is None:
            continue
        spec["canonical_slug"] = r["fixed"]["candidate"].split(":", 1)[-1]
        spec["canonical_url"] = r["fixed"]["url"]
        spec["host"] = r["fixed"]["url"].split("/")[2]
        spec["link_status"] = "ok"
        spec["verify_note"] = f"slug repaired -> {r['fixed']['candidate']} (verified by host)"
    for r in unresolved:
        spec = by_slug.get(r["slug"].lower())
        if spec is None:
            continue
        spec["link_status"] = "unconfirmed"
        spec["verify_note"] = ("GitHub 404; no verified alternative upstream — "
                               "slug needs Hassan's decision")
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"manifest updated; report: {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
