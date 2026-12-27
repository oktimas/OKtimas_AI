"""Repair the rows of Hassan's 650 list that GitHub answered 404 to.

Evidence first: the search sheet
(`scripts/verify_lesson_650_urls.py` -> brain/data/empire_lesson_650_url_candidates.json)
produced candidates; every replacement below is confirmed with
`GET /repos/{slug}` (200 = exists) *before* the list file is touched.  Nothing is
guessed and no row is deleted — the user's numbering is permanent.

Three outcomes, all recorded in brain/data/empire_batch_650_url_repairs.json:

  REPLACE    the project moved / was renamed / the slug was wrong -> new slug
  MIRRORLESS the real project has no public GitHub repo (official SVN, GitLab,
             Codeberg, vendor site) -> row keeps its slug with flag `m`
  DROP       the row duplicates another row of the same list, or names a project
             that does not exist -> row keeps its number with flag `x`

    python scripts/fix_lesson_650_urls.py --dry-run
    python scripts/fix_lesson_650_urls.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST = ROOT / "brain" / "data" / "empire_user_list_650.txt"
REPORT = ROOT / "brain" / "data" / "empire_batch_650_url_repairs.json"

# num -> confirmed replacement slug (verified before writing)
REPLACE = {
    49: "optiland/optiland",
    178: "stom79/Fedilab",
    225: "CZ-NIC/knot-resolver",
    229: "cjdelisle/cjdns",
    269: "yquake2/yquake2",
    293: "yeKcim/warmux",
    297: "GrangerHub/tremulous",
    321: "Stazed/rakarrack-plus",
    324: "Chowdhury-DSP/Multiverse-ChowDSP_ChowTape",
    340: "felixroos/kabelsalat",
    341: "dktr0/Punctual",
    342: "elthariel/non-daw",
    345: "baconpaul/airwin2rack",
    350: "tedfelix/rosegarden-official",
    423: "PyAutoLabs/PyAutoLens",
    443: "danielward27/flowjax",
    450: "clbarnes/zarr-python-n5",
    511: "Lumiwealth/lumibot",
    540: "InteractiveBrokers/tws-api-public",
    545: "dapphub/dapp-tools",
    549: "derekallard/BambooInvoice",
    564: "nutritionfactsorg/daily-dozen-android",
    569: "mkreiser/ESPN-Fantasy-Football-API",
    572: "OpenLigaDB/OpenLigaDB-Samples",
    577: "Simple-Web-Project/SimplyTranslate-Engines",
    592: "caseyscarborough/brewerydb-api",
    597: "kach/nearley",
    599: "rignaneseleo/SlimSocial-for-Facebook",
    602: "allourideas/allourideas.org",
    603: "assembl/assembl",
    620: "MetOffice/weather_datahub_utilities",
    637: "kedro-org/kedro-plugins",
    642: "deuxfleurs-org/garage",
}

# rows whose project has no public GitHub repository (official home named)
MIRRORLESS = {
    45: "JobShopLib — no public GitHub repo under that slug",
    169: "Tor Browser — gitlab.torproject.org/tpo/applications/tor-browser",
    171: "Cwtch — git.openprivacy.ca/cwtch.im/cwtch",
    188: "Rimgo — codeberg.org/rimgo/rimgo",
    190: "Hyperpipe — official source, no GitHub mirror",
    200: "LocalCDN — gitlab.com/nobody42/localcdn",
    233: "Arti — gitlab.torproject.org/tpo/core/arti",
    249: "dnsmasq — thekelleys.org.uk git",
    289: "T-Engine4 — te4.org / git.net-core.org/tome/t-engine4",
    290: "Speed Dreams — sourceforge.net/projects/speed-dreams",
    291: "Trigger Rally — sourceforge.net/projects/trigger-rally",
    292: "Extreme Tux Racer — sourceforge.net/projects/extremetuxracer",
    295: "TSE3 / Secret Chronicles — official distribution, no GitHub repo",
    298: "TORCS — sourceforge.net/projects/torcs",
    299: "Sauerbraten — sourceforge.net/projects/sauerbraten",
    399: "Open Peeps — openpeeps.com illustrations, no GitHub repo",
    403: "Maxima — sourceforge.net/projects/maxima",
    424: "Colossus — cosmology toolkit, no public GitHub repo under that slug",
    446: "xAct — xact.es tensor algebra package",
    447: "PARI/GP — pari.math.u-bordeaux.fr",
    563: "EnergyStats — no public GitHub repo under that slug",
    568: "BrewBlox — official code lives in the github.com/BrewBlox org (no single repo)",
    574: "tennis_atp — Jeff Sackmann data repo no longer public",
    575: "tennis_wta — Jeff Sackmann data repo no longer public",
    593: "sleeper-api-python — no public GitHub repo under that slug",
    594: "football-data-org-python — no public GitHub repo under that slug",
    595: "trip-planner — no public GitHub repo under that slug",
    598: "Barinsta — archived by its author, no public repo anymore",
    606: "LiquidFeedback — liquidfeedback.org official distribution",
    615: "PurpleAir API — no official GitHub client under that slug",
    619: "noaa-sdk — no public GitHub repo under that slug",
}

# rows covered by another row of the same list, or naming a project that does not exist
DROP = {
    39: "Alibaba MindOpt ships as a single product; the tuner lives inside it",
    44: "or-tools examples live inside google/or-tools (row 1)",
    50: "MindOpt APL ships inside the MindOpt package (row 39)",
    398: "facebookincubator/humaaans-js does not exist (concept project)",
    516: "pandas-ta was removed upstream; no public repository under that slug",
    542: "kiva/kiva-api-python does not exist",
    547: "HomeBank is not on GitHub (homebank.free.fr)",
    548: "FusionInvoice has no official GitHub repository",
}
def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-url-repair", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def exists(slug: str, retries: int = 3) -> bool:
    for attempt in range(retries):
        req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=HEAD)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.status == 200
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return False
            time.sleep(2 + attempt * 2)
        except Exception:  # DNS blip / timeout — retry, never assume "ok"
            time.sleep(2 + attempt * 2)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    text = LIST.read_text(encoding="utf-8")
    lines = text.splitlines()
    by_num = {}
    for index, line in enumerate(lines):
        m = re.match(r"^(\d+)\|", line.strip())
        if m:
            by_num[int(m.group(1))] = index

    report = {"replaced": [], "dropped": [], "mirrorless": [], "rejected": []}
    for num, slug in sorted(REPLACE.items()):
        if num not in by_num:
            report["rejected"].append({"num": num, "slug": slug, "why": "number not in list"})
            continue
        if exists(slug):
            report["replaced"].append({"num": num, "from": lines[by_num[num]].split("|")[1],
                                       "slug": slug})
            lines[by_num[num]] = "%d|%s|" % (num, slug)
        else:
            report["rejected"].append({"num": num, "slug": slug, "why": "404 on confirm"})
        time.sleep(0.3)

    for num, covered in sorted(DROP.items()):
        if num not in by_num:
            continue
        report["dropped"].append({"num": num, "was": lines[by_num[num]].split("|")[1],
                                  "why": covered})
        lines[by_num[num]] = "%d|-|x" % num

    for num, why in sorted(MIRRORLESS.items()):
        if num not in by_num:
            continue
        original = lines[by_num[num]].split("|")[1]
        report["mirrorless"].append({"num": num, "slug": original, "note": why})
        lines[by_num[num]] = "%d|%s|m" % (num, original)

    print(json.dumps({k: len(v) for k, v in report.items()}, indent=1))
    for item in report["rejected"]:
        print("  REJECTED %s -> %s (%s)" % (item["num"], item["slug"], item["why"]))
    if args.dry_run:
        return 0
    LIST.write_text("\n".join(lines) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote %s and %s" % (LIST.name, REPORT.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
