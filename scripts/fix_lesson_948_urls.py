"""Repair the unverified rows of Hassan's 948 list, evidence first.

GitHub's search API produced candidates (`verify_lesson_948_urls.py`).  This
script confirms each candidate with `GET /repos/{slug}` (200 = exists) and only
then rewrites that row in the list file.  Rows with no public GitHub repo are
kept in the list with flag `m` (mirror-less: official source lives on GitLab,
SourceForge, Savannah or the vendor) or `x` when another row already covers it.

    python scripts/fix_lesson_948_urls.py --dry-run
    python scripts/fix_lesson_948_urls.py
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

LIST = ROOT / "brain" / "data" / "empire_user_list_948.txt"

# num -> confirmed replacement slug (verified before writing)
REPLACE = {
    23: "live-clones/gmsh",
    26: "dgud/wings",
    29: "armory3d/armorpaint",
    37: "KDE/digikam",
    72: "craffel/pretty-midi",
    74: "Abjad/abjad",
    79: "sonic-visualiser/sonic-annotator",
    82: "Spijkervet/CLMR",
    120: "baresip/restund",
    128: "ietf-wg-masque/draft-ietf-masque-connect-udp",
    138: "mozilla/aom",
    139: "AOMediaCodec/SVT-AV1",
    185: "ITensor/ITensor",
    191: "TREX-CoE/qmckl",
    197: "Molcas/OpenMolcas",
    211: "quanshengwu/wannier_tools",
    232: "ccp5UK/dl-poly",
    265: "elyra-ai/elyra",
    266: "jupyterlab/jupyter-ai",
    327: "GENIVI/CANdevStudio",
    330: "pylessard/python-udsoncan",
    351: "ihedvall/mdflib",
    355: "hartkopp/can-isotp",
    405: "BrickSchema/py-brickschema",
    406: "Project-Haystack/haystack-defs",
    444: "IABTechLab/uid2docs",
    520: "connamara/quickfixn",
    521: "real-logic/artio",
    584: "1EdTech/lti-1-3-php-library",
    587: "1EdTech/caliper",
    593: "mit-cml/appinventor-sources",
    700: "projectfluent/python-fluent",
    702: "izimobil/polib",
    718: "PyCalendar/recurring-ical-events",
}

# rows that another row already covers, or whose project lives inside another repo
DROP = {87: "coqui-ai/TTS", 126: "moq-wg/moq-transport", 473: "PowerDNS/pdns",
        918: "vercel/next.js"}

# real projects with no public GitHub repo (official source elsewhere)
MIRRORLESS = {
    78: "Vamp plugins — code.soundsoftware.ac.uk",
    108: "karolpiczak keyword-spotting — no public GitHub repo",
    149: "xiph riff — part of the Ogg ecosystem",
    161: "Xanadu Cloud — vendor SDK, no public repo",
    169: "Rigetti forest-benchmarks — not public on GitHub",
    180: "ALPS — algo.inria.fr/alps",
    182: "SyTen — official tarball distribution",
    184: "pyblock3 — block3 official distribution",
    189: "ALF — gitlab.com/ALF-Project/ALF",
    193: "Nexus (qmcpack) — official distribution",
    204: "SIESTA — gitlab.com/siesta-project/siesta",
    207: "BerkeleyGW — official SVN distribution",
    210: "EPW — distributed inside Quantum ESPRESSO",
    224: "NAMD — gitlab.com/UIUC-PPL/namd",
    226: "AmberTools — official source release",
    233: "DL_MONTE — CCP5 distribution",
    242: "PARI/GP — pari.math.u-bordeaux.fr",
    243: "Maxima — sourceforge.net/projects/maxima",
    245: "REDUCE — sourceforge.net/projects/reduce-algebra",
    248: "CoCoA — cocoa.dima.unige.it",
    309: "SimPy — gitlab.com/team-simpy/simpy",
    310: "SimJulia — Julia registry/gitlab mirror",
    348: "OpenXC — official distribution",
    358: "OpenADR 2.0b — OpenADR Alliance specification",
    368: "OpenDSS TCL — dss-extensions distribution",
    401: "OpenSCADA — oscada.org",
    503: "policyd-spf — launchpad.net/policyd-spf",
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


def exists(slug: str) -> bool:
    req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status == 200
    except urllib.error.HTTPError:
        return False
    except Exception:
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
        ok = exists(slug)
        if ok:
            report["replaced"].append({"num": num, "slug": slug})
            idx = by_num[num]
            lines[idx] = "%d|%s" % (num, slug)
        else:
            report["rejected"].append({"num": num, "slug": slug})
        time.sleep(0.4)
    for num, covered in sorted(DROP.items()):
        report["dropped"].append({"num": num, "covered_by": covered})
        lines[by_num[num]] = "%d|-|x" % num
    for num, why in sorted(MIRRORLESS.items()):
        report["mirrorless"].append({"num": num, "note": why})
        original = lines[by_num[num]].split("|")[1]
        lines[by_num[num]] = "%d|%s|m" % (num, original)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()}, indent=1))
    for item in report["rejected"]:
        print("  rejected %s -> %s" % (item["num"], item["slug"]))
    if args.dry_run:
        return 0
    LIST.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ROOT / "brain" / "data" / "empire_batch_948_url_repairs.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote %s" % LIST.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
